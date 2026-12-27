import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { overheadRows, proofComparison } from '../src/features/blockchain/overhead.js'
import { diskRows, diskComparison, footprintPolicy } from '../src/features/monitoring/diskGrowth.js'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { workspaces } = await vite.ssrLoadModule('/src/routes/routeConfig.js')
const { default: Ledger } = await vite.ssrLoadModule('/src/features/blockchain/LedgerOverhead.jsx')
const { default: Trends } = await vite.ssrLoadModule('/src/features/monitoring/ResourceTrends.jsx')
const { default: Results } = await vite.ssrLoadModule('/src/features/analytics/Results.jsx')
const render = (component, props) => renderToStaticMarkup(createElement(component, { workspace: workspaces[0], ...props }))

// Synthetic stationery measurements only. No proofs or filesystem access.
const base = { authorized: true, experiment: 'Paper trial', study: 'Stationery', distribution: 'IID',
  source: 'Synthetic workbook', scope: 'Overall' }
const proof = {
  ...base, kind: 'proof', operation: 'Merkle proof verification', scheme: 'Test structure', algorithm: 'Test algorithm',
  definition: 'Elapsed check duration', validators: 'Fixture set', workload: 'Paper sorting',
  configuration: 'Desk fixture', interval: 'First minute', windowMs: 60000, sampleCount: 4,
  points: [
    { depth: 2, siblings: 5, unit: 's', value: 0.025, outcome: 'Successful' },
    { depth: 1, unit: 'ms', value: 7, outcome: 'Failed' },
    { depth: 3, unit: 'ms', value: 9, outcome: 'Incomplete' },
    { depth: 0, unit: 'ms', value: 0 },
  ],
}
const bytes = value => ({ value, unit: 'bytes' })
const disk = {
  ...base, mode: 'research', metric: 'Disk storage growth', category: 'Generated artifacts', basis: 'Logical',
  definition: 'Output files only', baseline: 'First snapshot',
  points: [
    { startMs: 0, endMs: 1000, size: bytes(80), change: bytes(40) },
    { startMs: 1000, endMs: 2000, size: bytes(64), change: bytes(-16) },
    { startMs: 2000, endMs: 3000, size: bytes(64), change: bytes(0) },
    { startMs: 4000, endMs: 5000, size: bytes(90) },
  ],
}
const view = { category: 'Resource efficiency', scope: base.scope, study: base.study, distribution: 'IID' }

test('depth, sibling count and independent outcome labels survive normalization', () => {
  const { rows } = overheadRows(proof)
  assert.deepEqual(rows.map(r => r.values[0]), [0, 7, 25, null])
  assert.match(rows[0].label, /Unknown/)
  assert.match(rows[1].label, /Failed/)
  assert.match(rows[2].label, /Depth 2.*Sibling hashes 5.*Successful/)
  assert.match(rows[3].label, /Incomplete/)
})

test('invalid proof metadata and duration withheld, explicit undefined remains distinct', () => {
  const change = patch => overheadRows({ ...proof, points: [{ ...proof.points[0], ...patch }, ...proof.points.slice(1)] })
  for (const patch of [{ depth: -1 }, { depth: 0.5 }, { siblings: -1 }, { value: -1 }, { value: Infinity },
    { unit: 'minutes' }, { scheme: 'Other' }, { algorithm: 'Other' }, { definition: 'Other' }]) assert.ok(change(patch).message)
  assert.equal(change({ value: null, undefined: true }).rows[2].values[0], 'undefined')
  assert.ok(overheadRows({ ...proof, sampleCount: 1 }).message)
  assert.ok(overheadRows({ ...proof, algorithm: undefined }).rows)
})

test('proof comparisons require compatible scheme, algorithm and execution conditions', () => {
  const next = { ...proof, experiment: 'Second' }
  assert.equal(proofComparison([proof, next]).maximum, 25)
  for (const key of ['scheme', 'algorithm', 'definition', 'configuration', 'workload']) {
    assert.ok(proofComparison([proof, { ...next, [key]: 'Other' }]).message)
  }
})

test('signed changes, zero and missing intervals remain separate from end sizes', () => {
  const { rows } = diskRows({ ...disk, points: [...disk.points].reverse() })
  assert.deepEqual(rows.map(r => r.values), [[40, 80], [-16, 64], [0, 64], [null, 90]])
  assert.equal(rows[3].startMs, 4000)
  assert.equal(diskRows({ ...disk, points: [{ ...disk.points[0], change: { unit: 'bytes', undefined: true } }] })
    .rows[0].values[0], 'undefined')
})

test('reject malformed sizes, overlapping windows, mismatched scope and private paths', () => {
  for (const patch of [{ size: bytes(-1) }, { change: bytes(1.5) }, { change: { value: 1, unit: 'MB' } },
    { startMs: undefined }, { endMs: 0 }, { endMs: 1200 }, { change: { ...bytes(1), baseline: 'Other' } }]) {
    assert.ok(diskRows({ ...disk, points: [{ ...disk.points[0], ...patch }, ...disk.points.slice(1)] }).message)
  }
  assert.ok(diskRows({ ...disk, source: '/private/location' }).message)
  for (const patch of [{ category: 'Project' }, { basis: 'Allocated' }, { scope: 'Hospital A' }, { baseline: 'Other' }]) {
    assert.ok(diskComparison([disk, { ...disk, experiment: 'Second', ...patch }]).message)
  }
})

test('only a matching complete logical footprint can be assessed against a policy', () => {
  const policy = patch => footprintPolicy(diskRows({ ...disk, fullFootprint: true, ...patch }))
  assert.match(policy({ category: 'Frontend' }), /700 MB/)
  assert.match(policy({ category: 'Project' }), /3 GB.*4 GB/)
  for (const patch of [{}, { category: 'Cache' }, { category: 'Project', basis: 'Allocated' },
    { category: 'Frontend', fullFootprint: false }]) assert.equal(policy(patch), null)
})

test('series, run and view bounds return feedback without partial rendering', () => {
  assert.ok(overheadRows({ ...proof, points: Array(501).fill(proof.points[0]) }).message)
  assert.ok(diskRows({ ...disk, points: Array(501).fill(disk.points[0]) }).message)
  assert.match(diskComparison(Array(5).fill(disk)).message, /four/)
  assert.match(proofComparison(Array(5).fill(proof)).message, /four/)
  assert.match(render(Ledger, { panels: Array(9).fill(proof) }), /eight panels/)
  assert.match(render(Trends, { view, panels: Array(9).fill(disk) }), /eight panels/)
})

test('accessible analytics alternatives include signed baseline and outcome text', () => {
  const show = (category, evidence) => render(Results, { state: 'available', view: { ...view, category }, evidence })
  const storage = show(view.category, { resources: [disk] })
  const timing = show('Audit overhead', { overhead: [proof] })
  for (const html of [storage, timing]) {
    for (const part of ['<caption', 'scope="row"', 'scope="col"', 'Measurement details', 'Synthetic workbook']) {
      assert.ok(html.includes(part))
    }
  }
  assert.match(storage, /x1="50%".*<td>-16<\/td>/)
  assert.match(timing, /Failed.*Successful.*Incomplete/)
})

test('hospital views exclude proofs, operational disk panels and unapproved studies', () => {
  for (const workspace of workspaces.slice(1)) {
    const scope = workspace.label
    assert.doesNotMatch(render(Ledger, { workspace, panels: [proof] }), /Test structure/)
    assert.doesNotMatch(render(Ledger, { workspace, view: { ...view, scope, category: 'Audit overhead' },
      panels: [{ ...proof, scope }] }), /Test structure/)
    const show = patch => render(Trends, { workspace, view: { ...view, scope },
      panels: [{ ...disk, scope, releaseApproved: true, ...patch }] })
    assert.match(show({}), /Synthetic workbook/)
    for (const patch of [{ mode: 'operational' }, { scope: 'Overall' }, { releaseApproved: false }]) {
      assert.doesNotMatch(show(patch), /Synthetic workbook/)
    }
  }
})
