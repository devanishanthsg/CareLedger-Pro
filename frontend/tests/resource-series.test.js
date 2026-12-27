import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { comparison, resourceSeries, toMiB } from '../src/features/monitoring/resourceSeries.js'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { workspaces } = await vite.ssrLoadModule('/src/routes/routeConfig.js')
const { default: Trends } = await vite.ssrLoadModule('/src/features/monitoring/ResourceTrends.jsx')
const { default: Results } = await vite.ssrLoadModule('/src/features/analytics/Results.jsx')
const render = (component, props) => renderToStaticMarkup(createElement(component, { workspace: workspaces[0], ...props }))

// Synthetic stationery examples only.
const base = {
  mode: 'research', authorized: true, scope: 'Overall', study: 'Stationery', distribution: 'IID',
  experiment: 'Paper trial', source: 'Synthetic profiler', level: 'Process', protocol: 'Fixed interval',
  configuration: 'Desk fixture', environment: 'Isolated test', workload: 'Paper sorting',
  durationMs: 5000, cadenceMs: 1000, sampleCount: 4, comparisonDesign: 'Paired sorters',
}
const point = (elapsedMs, value) => ({ elapsedMs, value })
const cpu = {
  ...base, metric: 'CPU utilization', cpuBasis: 'capacity', definition: 'Share of available capacity', unit: '%',
  points: [point(5000, 40), point(1000, 60), point(0, 0), point(2000, null), point(4000, 20)],
  mean: { method: 'Sample mean', unit: '%', sampleCount: 4, value: 30 },
}
const memory = {
  ...base, metric: 'Memory consumption', memoryBasis: 'Resident', unit: 'bytes', definition: 'Resident footprint',
  points: [point(0, 1048576), point(1000, 2097152), point(3000, 1572864), point(4000, 1048576)],
}
const panels = [cpu, memory]
const view = { category: 'Resource efficiency', scope: base.scope, study: base.study, distribution: 'IID' }

const one = (panel, value) => resourceSeries({ ...panel, points: [point(0, value)], sampleCount: 1, mean: null })

test('CPU percentage requires an explicit basis, scope and appropriate domain', () => {
  for (const value of [0, 100]) assert.equal(one(cpu, value).peak, value)
  for (const value of [-1, 101, NaN, Infinity, '12']) assert.ok(one(cpu, value).message)
  for (const patch of [{ unit: 'bytes' }, { cpuBasis: undefined }, { level: null }, { definition: '' }]) {
    assert.ok(one({ ...cpu, ...patch }, 25).message)
  }
  assert.equal(one({ ...cpu, level: 'System', cpuBasis: 'summed-cores', definition: 'Core sum' }, 225).peak, 225)
})

test('memory retains source bytes and converts binary MiB exactly', () => {
  assert.equal(toMiB(1048576), 1)
  assert.notEqual(toMiB(1000000), 1)
  assert.equal(resourceSeries(memory).peak, 2)
  assert.equal(resourceSeries(memory).rows[0].intervals[0], '1048576 bytes')
  for (const value of [-1, 1.5, Infinity, 2 ** 53]) assert.ok(one(memory, value).message)
  assert.ok(one({ ...memory, unit: 'MB' }, 1).message)
  assert.equal(one({ ...memory, memoryBasis: 'Virtual' }, 0).peak, 0)
})

test('ordered samples retain zero, missing and undefined without inflating count', () => {
  const data = resourceSeries({ ...cpu, points: [...cpu.points, { elapsedMs: 3000, undefined: true }] })
  assert.deepEqual(data.rows.map(r => r.values[0]), [0, 60, undefined, 'undefined', 20, 40])
  assert.equal(data.latest.elapsedMs, 5000)
  assert.equal(data.sampleCount, 4)
  assert.equal(data.peak, 60)
  assert.equal(data.mean, 30)
  assert.equal(data.rows[1].peak, true)
})

test('reject duplicates, invalid clocks, contradictory scope and oversized windows', () => {
  for (const elapsedMs of [0, -1, 6000, NaN, '3000']) {
    assert.ok(resourceSeries({ ...cpu, points: [...cpu.points, point(elapsedMs, null)] }).message)
  }
  for (const patch of [{ sampleCount: 7 }, { cadenceMs: 0 }, { points: [{ elapsedMs: 0, level: 'System' }] }]) {
    assert.ok(resourceSeries({ ...cpu, ...patch }).message)
  }
  assert.match(resourceSeries({ ...cpu, points: Array(501).fill(cpu.points[0]) }).message, /500/)
})

test('gaps block lines and irregular spacing generates no mean or cadence assumption', () => {
  const chart = panel => render(Trends, { view, panels: [panel] })
  assert.equal(chart(cpu).match(/stroke="var\(--teal\)"/g).length, 2)
  assert.equal(chart(memory).match(/stroke="var\(--teal\)"/g).length, 2)
  const irregular = { ...memory, cadenceMs: null, protocol: 'Irregular' }
  assert.doesNotMatch(chart(irregular), /stroke="var\(--teal\)"|Supplied sample mean/)
  assert.match(chart(irregular), /Points only/)
  assert.ok(resourceSeries({ ...cpu, mean: { ...cpu.mean, method: 'Time-weighted mean' } }).message)
})

test('shared scales require compatible evidence for every run', () => {
  const second = { ...memory, experiment: 'Paper trial B' }
  assert.equal(comparison([memory, second]).ceiling, 2)
  for (const key of ['definition', 'protocol', 'configuration', 'environment', 'workload', 'comparisonDesign']) {
    assert.ok(comparison([memory, second, { ...memory, experiment: 'Third', [key]: 'Other' }]).message)
  }
  for (const patch of [{ memoryBasis: 'Virtual' }, { level: 'System' }, { cadenceMs: 500 }, { durationMs: 6000 }]) {
    assert.ok(comparison([memory, { ...second, ...patch }]).message)
  }
})

test('numerical alternatives, elapsed labels and sampled maxima stay separate from policy', () => {
  const html = render(Results, { view, state: 'available', evidence: { resources: panels } })
  for (const text of ['Elapsed time (ms)', 'scope="row"', 'scope="col"', 'Observed peak', 'Sampling can miss',
    '2097152 bytes', '2 MiB', 'Synthetic profiler', 'Historical research measurements', 'Supplied sample mean']) {
    assert.ok(html.includes(text), text)
  }
  assert.doesNotMatch(html, /700 MB|4 GB|3 GB/)
})

test('only administrators can see operational telemetry and research requires approved scope', () => {
  const operational = [{ ...cpu, mode: 'operational' }]
  assert.match(render(Trends, { panels: operational }), /Synthetic profiler/)
  assert.doesNotMatch(render(Trends, { panels }), /Synthetic profiler/)
  for (const workspace of workspaces.slice(1)) {
    assert.doesNotMatch(render(Trends, { workspace, panels: operational }), /Synthetic profiler/)
    for (const scope of [workspace.label, 'Authorized global']) {
      const show = patch => render(Trends, { workspace, view: { ...view, scope },
        panels: [{ ...memory, scope, releaseApproved: true, ...patch }] })
      assert.match(show({}), /Synthetic profiler/)
      for (const patch of [{ scope: 'Overall' }, { study: 'Other' }, { authorized: false },
        { releaseApproved: false }, { mode: 'operational' }, { distribution: 'Other' }]) {
        assert.doesNotMatch(show(patch), /Synthetic profiler/)
      }
    }
  }
})
