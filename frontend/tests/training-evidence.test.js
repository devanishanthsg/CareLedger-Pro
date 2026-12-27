import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { historyRows, partitionRows, resourceRows, weightRows } from '../src/features/federated-learning/evidence.js'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { workspaces } = await vite.ssrLoadModule('/src/routes/routeConfig.js')
const { AnalyticsEvidence, default: TrainingEvidence } =
  await vite.ssrLoadModule('/src/features/federated-learning/TrainingEvidence.jsx')
const render = (component, props) => renderToStaticMarkup(createElement(component, { workspace: workspaces[0], ...props }))

// Synthetic stationery only.
const score = { metric: 'Accuracy', calculation: 'correct/total', unit: '%', value: 25 }
const run = {
  experiment: 'Paper trial', task: 'Stationery', model: 'Sorter', lineage: 'Desk', dataset: 'Pencils',
  population: 'Shelf', protocol: 'Holdout', configuration: 'Fixed', trainingData: 'Drawer',
  partition: 'IID', partitionRecipe: 'Shuffle', seed: 0, method: 'Federated', round: 1,
  scope: 'Overall', measurement: score,
}
const history = [5, 2, 1, 6].map(round => ({ ...run, round, measurement: { ...score, value: round * 10 } }))
const pair = [run, { ...run, experiment: 'Paper split', partition: 'Non-IID', partitionRecipe: 'Grouped',
  measurement: { ...score, value: 0.5, unit: 'fraction' } }]
const view = { scope: 'Overall', study: run.task, distribution: 'IID' }
const rounds = [
  { round: 1, updates: { 'Hospital A': 'Update accepted', 'Hospital B': 'Update rejected', 'Hospital C': 'Update accepted' } },
  { round: 2, updates: { 'Hospital A': 'Participated', 'Hospital B': 'Did not participate' } },
]
const entries = [{ site: 'Hospital A', round: 1, unit: '%', value: 25 },
  { site: 'Hospital C', round: 1, unit: 'fraction', value: 0.75 }]
const weights = { disclosureApproved: true, rule: 'FedAvg', round: 1, complete: true, entries }
const network = { kind: 'Model download', basis: 'Measured', boundary: 'Serialized payload',
  definition: 'One receiver per round', points: [{ round: 1, value: 0, unit: 'bytes' }, { round: 2, value: 64, unit: 'bytes' }] }
const timing = { kind: 'Round duration', basis: 'Wall clock', definition: 'Start to completion',
  points: [{ round: 1, value: 0.5, unit: 's' }, { round: 2, value: 250, unit: 'ms' }] }
const evidence = { scope: 'Overall', experiment: run.experiment, rounds, weights,
  resources: [network, timing].map(panel => ({ ...panel, scope: 'Overall', experiment: run.experiment })) }

test('federated windows honor 500 observations, four runs and eight panels without truncation', () => {
  const points = Array.from({ length: 501 }, (_, i) => ({ round: i + 1, unit: 'bytes', value: i }))
  const show = patch => render(TrainingEvidence, { evidence: { ...evidence, ...patch } })
  const panel = evidence.resources[0]
  assert.equal(resourceRows({ ...panel, points: points.slice(1) }).rows.length, 500)
  assert.equal(resourceRows({ ...panel, points }), null)
  assert.match(show({ rounds: points }), /500 observations/)
  assert.match(show({ resources: [{ ...panel, points }] }), /500 observations/)
  assert.match(show({ resources: Array(5).fill(panel) }), /four runs/)
  assert.match(show({ resources: Array(7).fill(panel) }), /eight panels/)
  assert.match(historyRows(Array(501).fill(run)).message, /500/)
  assert.match(render(AnalyticsEvidence, { view, evidence: { history: Array(501).fill(run) } }), /500/)
})

test('conflicting nested round scope cannot release participation or weights', () => {
  const html = render(TrainingEvidence, { evidence: { ...evidence, rounds: [{ ...rounds[0], scope: 'Other' }] } })
  assert.doesNotMatch(html, /Update accepted|Applied share/)
  assert.match(html, /scope or experiment/)
})

test('ordered checkpoints connect only consecutive rounds and include a numerical table', () => {
  assert.deepEqual(historyRows(history).rows.map(r => r.round), [1, 2, 5, 6])
  const html = render(AnalyticsEvidence, { view, evidence: { history } })
  assert.equal(html.match(/stroke="var\(--teal\)"/g).length, 2)
  assert.match(html, /Training round.*scope="row">1<\/th><td>0.1/)
  assert.match(html, /Measurement details/)
})

test('invalid, duplicate, unrelated and unverified initial rounds are withheld', () => {
  for (const patch of [{ round: 0 }, { round: -1 }, { round: 1 }, { round: 2, seed: 3 },
    { round: 2, population: 'Other' }, { round: 2, measurement: { ...score, unit: 'bytes' } }]) {
    assert.ok(historyRows([run, { ...run, ...patch }]).message)
  }
  const initial = { ...run, initialEvaluation: true, round: 0, measurement: { ...score, value: 0 } }
  assert.equal(historyRows([initial]).rows[0].values[0], 0)
  assert.ok(historyRows([{ ...initial, measurement: { ...score, value: null } }]).message)
})

test('explicit gaps remain missing and training loss needs a defined objective', () => {
  const missing = { ...run, round: 2, measurement: { ...score, value: null } }
  assert.equal(historyRows([run, missing]).rows[1].values[0], undefined)
  const loss = { metric: 'Training loss', calculation: 'Mean squared error', value: 0, unit: 'objective units' }
  assert.equal(historyRows([{ ...run, measurement: loss }]).rows[0].values[0], 0)
  assert.ok(historyRows([{ ...run, measurement: { ...loss, calculation: '' } }]).message)
})

test('partition plots require matched seed, population, round and protocol', () => {
  assert.deepEqual(partitionRows(pair).rows[0].values, [0.25, 0.5])
  for (const patch of [{ seed: 1 }, { population: 'Other' }, { round: 3 }, { protocol: undefined }, { partition: 'IID' }]) {
    assert.ok(partitionRows([run, { ...pair[1], ...patch }]).message)
  }
})

test('participation has five textual states and scoped headers', () => {
  const html = render(TrainingEvidence, { evidence })
  for (const label of ['Participated', 'Update rejected', 'Update accepted', 'Unknown', 'Did not participate',
    'scope="col"', 'scope="row"', 'Complete', '0.75']) assert.ok(html.includes(label))
})

test('complete coefficients respect units, tolerance, membership, permission and identity', () => {
  const check = patch => weightRows({ ...weights, ...patch }, rounds)
  assert.equal(check({})[0].values[0], 0.25)
  assert.ok(check({ entries: [entries[0], { ...entries[1], value: 0.7500000001 }] }))
  for (const patch of [{ site: 'Hospital A' }, { site: 'Hospital B' }, { unit: undefined }, { value: -1 },
    { value: NaN }, { value: 0.7 }, { value: 0.8 }, { round: 2 }]) {
    assert.equal(check({ entries: [entries[0], { ...entries[1], ...patch }] }), null)
  }
  assert.equal(check({ disclosureApproved: false }), null)
  assert.equal(check({ entries: [entries[0]] }), null)
  assert.equal(check({ complete: false, entries: [entries[0]] })[0].values[0], 0.25)
})

test('byte boundaries, supplied totals, missing and zero remain distinct', () => {
  assert.equal(resourceRows(network).rows[0].values[0], 0)
  for (const patch of [{ value: 0.5 }, { value: -1 }, { unit: 'MB' }, { basis: 'Estimated' }, { boundary: 'Network traffic' }]) {
    assert.equal(resourceRows({ ...network, points: [{ ...network.points[0], ...patch }] }), null)
  }
  const total = { ...network, kind: 'Total communication' }
  assert.equal(resourceRows(total), null)
  assert.equal(resourceRows({ ...total, points: [{ unit: 'bytes', value: 10 }] }).rows[0].label, 'Supplied total')
  assert.equal(resourceRows({ ...network, points: [{ round: 2 }] }).rows[0].values[0], undefined)
})

test('duration normalizes seconds but never mixes clock and processor definitions', () => {
  assert.deepEqual(resourceRows(timing).rows.map(row => row.values[0]), [500, 250])
  assert.equal(resourceRows({ ...timing, points: [{ ...timing.points[0], basis: 'Summed client processing' }] }), null)
})

test('hospital scope hides other columns, weights, mismatched resources and partition pairs', () => {
  for (const workspace of workspaces.slice(1)) {
    const html = render(TrainingEvidence, { workspace, evidence: { ...evidence, scope: workspace.label } })
    assert.match(html, new RegExp(workspace.label))
    for (const site of workspaces.slice(1)) if (site !== workspace) assert.ok(!html.includes(site.label))
    assert.doesNotMatch(html, /FedAvg|Model download|Round duration/)
    assert.doesNotMatch(render(AnalyticsEvidence, { workspace, view, evidence: { history, pair } }), /Pencils|Non-IID/)
  }
  assert.doesNotMatch(render(AnalyticsEvidence, { view: { ...view, study: 'Other' }, evidence: { history, pair } }), /Pencils/)
})
