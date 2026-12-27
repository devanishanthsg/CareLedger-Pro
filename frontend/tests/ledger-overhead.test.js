import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { overheadRows } from '../src/features/blockchain/overhead.js'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { workspaces } = await vite.ssrLoadModule('/src/routes/routeConfig.js')
const { default: Ledger } = await vite.ssrLoadModule('/src/features/blockchain/LedgerOverhead.jsx')
const { default: Results } = await vite.ssrLoadModule('/src/features/analytics/Results.jsx')
const render = (component, props) => renderToStaticMarkup(createElement(component, { workspace: workspaces[0], ...props }))

// Isolated nonclinical rendering and validation cases.
const base = {
  authorized: true, scope: 'Overall', study: 'Stationery', distribution: 'IID',
  experiment: 'Paper timing trial', source: 'Synthetic stopwatch', interval: 'First minute', windowMs: 60000,
  validators: 'Test configuration A', workload: 'Paper sorting', configuration: 'Desk fixture', sampleCount: 3,
}
const ms = value => ({ value, unit: 'ms' })
const percentile = value => ({ ...ms(value), sampleCount: 3, outcome: 'Confirmed' })
const latency = {
  ...base, kind: 'latency', operation: 'Transaction confirmation', definition: 'Elapsed from submission to finality',
  start: 'Submission', end: 'Finality', population: 'Confirmed', observed: true, statisticMethod: 'Nearest rank',
  statistics: { Median: percentile(12), P95: percentile(30), P99: percentile(30) },
  points: [{ outcome: 'Confirmed', unit: 's', value: 0.012 }, { outcome: 'Timed out' }, { outcome: 'Failed' }],
}
const audit = {
  ...base, kind: 'audit', operation: 'Audit record verification', definition: 'Start to completion',
  points: [{ ...ms(0), outcome: 'Successful' }, { ...ms(7), outcome: 'Failed' }, { outcome: 'Incomplete' }],
}
const bytes = value => ({ value, unit: 'bytes' })
const hash = {
  ...base, kind: 'hash', operation: 'Model hash verification', definition: 'Verifier elapsed time',
  algorithm: 'Test algorithm A', points: [32, 8, 16].map(size => ({ size: bytes(size), ...ms(size / 4) })),
}
const storage = {
  ...base, kind: 'storage', definition: 'Recorded ledger directory', operation: 'Storage snapshot',
  points: [{ height: 4, size: bytes(96) }, { height: 1, size: bytes(80) },
    { height: 2, size: bytes(64), change: bytes(-16), event: 'Cleanup' }, { height: 3 }],
}
const panels = [latency, audit, hash, storage]

test('the run limit covers ordinary ledger panels as well as proof timing', () => {
  assert.match(render(Ledger, { panels: Array(5).fill(audit) }), /four runs/)
})

const values = panel => overheadRows(panel).rows.map(row => row.values[0])
const rejected = panel => assert.ok(overheadRows(panel).message)

test('supplied confirmation statistics and seconds normalize to ms', () => {
  assert.deepEqual(values(latency), [12, 30, 30, 12, null, null])
  assert.deepEqual(values({ ...latency, statistics: undefined, points: [
    { ...ms(0), outcome: 'Confirmed' }, { outcome: 'Confirmed' },
  ] }), [0, null])
})

test('submission, acceptance, failure and timeout are never confirmed durations', () => {
  for (const outcome of ['Accepted', 'Submitted', 'Failed', 'Pending', 'Timed out']) {
    assert.deepEqual(values({ ...latency, statistics: undefined, points: [{ ...ms(0), outcome }] }), [null])
    rejected({ ...latency, end: outcome })
  }
})

test('require ordered percentiles from the same confirmed sample', () => {
  for (const patch of [{ value: 11 }, { value: 31 }, { sampleCount: 2 }, { sampleCount: undefined },
    { outcome: 'Submitted' }, { unit: 'min' }, { value: NaN }]) {
    rejected({ ...latency, statistics: { ...latency.statistics, P95: { ...percentile(30), ...patch } } })
  }
  for (const patch of [{ observed: false }, { definition: '' }, { sampleCount: undefined }, { sampleCount: 0 },
    { statisticMethod: '' }, { interval: '' }, { windowMs: -1 }]) rejected({ ...latency, ...patch })
})

test('audit outcome remains independent of elapsed time and incomplete spans are omitted', () => {
  assert.deepEqual(values(audit), [0, 7, null])
  assert.match(overheadRows(audit).rows[1].label, /Failed/)
  for (const patch of [{ value: -1 }, { value: Infinity }, { unit: undefined }, { outcome: undefined }]) {
    rejected({ ...audit, points: [{ ...audit.points[0], ...patch }, ...audit.points.slice(1)] })
  }
})

test('artifact verification groups by validated byte size without inferring outcomes', () => {
  assert.deepEqual(values(hash), [2, 4, 8])
  assert.match(overheadRows(hash).rows[0].label, /8 bytes.*Unknown/)
  for (const size of [bytes(-1), bytes(0.5), ms(1), null]) {
    rejected({ ...hash, points: [{ ...hash.points[0], size }, ...hash.points.slice(1)] })
  }
  rejected({ ...hash, algorithm: undefined })
})

test('incompatible evidence is withheld across every observation', () => {
  for (const key of ['validators', 'workload', 'configuration', 'experiment', 'definition', 'operation',
    'source', 'interval', 'windowMs', 'sampleCount', 'scope', 'algorithm']) {
    rejected({ ...hash, points: [...hash.points.slice(0, 2), { ...hash.points[2], [key]: 'Other' }] })
  }
})

test('ledger storage accepts pruning and breaks steps at missing heights', () => {
  assert.deepEqual(values(storage), [80, 64, null, 96])
  assert.deepEqual(overheadRows(storage).rows[1].values, [64, -16])
  for (const patch of [{ height: 1 }, { size: bytes(-1) }, { size: bytes(1.5) }, { change: ms(1) }]) {
    rejected({ ...storage, points: [{ ...storage.points[0], ...patch }, ...storage.points.slice(1)] })
  }
  const html = render(Ledger, { panels: [storage] })
  assert.equal(html.match(/stroke="var\(--teal\)"/g).length, 1)
  assert.match(html, /Cleanup.*<td>-16<\/td>/)
})

test('tables expose numerical alternatives, sources and measurement details', () => {
  const html = render(Ledger, { panels })
  for (const marker of ['<caption', 'scope="row"', 'scope="col"', 'Synthetic stopwatch', 'Measurement details',
    'Test algorithm A', 'P99', 'Timed out', 'Incomplete', 'Signed change']) assert.ok(html.includes(marker))
  assert.equal(html.match(/<table>/g).length, 4)
  assert.doesNotMatch(render(Ledger, { panels: [{ ...audit, authorized: false }] }), /Synthetic stopwatch/)
})

test('hospitals see only approved scoped summaries and no explorer details', () => {
  for (const workspace of workspaces.slice(1)) {
    const view = { scope: workspace.label, category: 'Audit overhead', study: base.study, distribution: 'IID' }
    const summary = { ...latency, scope: view.scope, points: [], summaryApproved: true }
    const show = (panel, state = 'available') => render(Results, { workspace, view, state, evidence: { overhead: [panel] } })
    assert.match(show(summary), /P99/)
    assert.doesNotMatch(render(Ledger, { workspace, panels: [summary] }), /P99/)
    assert.doesNotMatch(show(summary, 'loading'), /P99/)
    for (const patch of [{ points: latency.points }, { scope: 'Overall' }, { summaryApproved: false },
      { study: 'Other' }, { distribution: 'Other' }, { authorized: false }]) {
      assert.doesNotMatch(show({ ...summary, ...patch }), /Synthetic stopwatch|P99/)
    }
  }
})
