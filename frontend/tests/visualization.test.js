import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { default: Visualization } = await vite.ssrLoadModule('/src/components/visualization/Visualization.jsx')
test('shared shell rejects oversized inputs before plot or table rendering', () => {
  for (const patch of [{ rows: Array(501).fill(props.rows[0]) }, { series: Array(5).fill(props.series[0]) }]) {
    const html = renderToStaticMarkup(createElement(Visualization, { ...props, ...patch }))
    assert.match(html, /500 observations/)
    assert.doesNotMatch(html, /<table|<svg/)
  }
})
const props = {
  title: 'Paper inventory', description: 'Checked stock', state: 'available',
  source: 'Fixture workbook', unit: 'sheets', caption: 'Stock by shelf', rowHeading: 'Shelf',
  series: [{ label: 'Lined' }, { label: 'Plain', symbol: 'square' }],
  rows: [{ label: 'Upper', values: [0, 5] }, { label: 'Lower', values: [null, 'undefined'] }],
  provenance: { study: 'Stationery', experiment: 'Sample', model: 'Draft', seed: 0,
    dataset: 'Workbook', partition: 'By shelf', timestamp: 'Fixture time', privateField: 'excluded' },
  renderPlot: ({ rows }) => createElement('svg', { viewBox: '0 0 10 10', 'data-count': rows.length }),
}
const render = overrides => renderToStaticMarkup(createElement(Visualization, { ...props, ...overrides }))

test('each title, description and scroll region resolves within a unique instance', () => {
  const html = renderToStaticMarkup(createElement('div', null,
    createElement(Visualization, props), createElement(Visualization, props)))
  const ids = Array.from(html.matchAll(/ id="([^"]+)"/g), match => match[1])
  assert.equal(new Set(ids).size, 6)
  for (const id of ids) assert.ok(html.includes('aria-labelledby="' + id + '"') ||
    html.includes('aria-describedby="' + id + '"'))
  assert.match(html, /<h2 [^>]*>Paper inventory/)
})

for (const [state, expected] of Object.entries({
  loading: 'Loading measurements', empty: 'No observations', unavailable: 'Measurements unavailable',
  disconnected: 'source disconnected', error: 'role="alert"',
})) {
  test(state + ' hides stale data and avoids drawing', () => {
    const html = render({ state, renderPlot: () => assert.fail() })
    assert.ok(html.includes(expected))
    assert.doesNotMatch(html, /<table|Fixture workbook|Stationery|<svg/)
  })
}

test('available empty collection differs from absent measurements', () => {
  assert.match(render({ rows: [] }), /No observations/)
  assert.match(render({ rows: null }), /Measurements unavailable/)
})

test('numerical alternative identifies rows, columns, units and caption', () => {
  const html = render()
  assert.match(html, /<caption [^>]*>Stock by shelf \(sheets\)/)
  assert.match(html, /scope="col">Lined \(sheets\)/)
  assert.match(html, /scope="row">Upper/)
  assert.match(html, /data-count="2"/)
  assert.match(render({ renderPlot: null }), /<table>/)
})

test('zero, missing, undefined and invalid readings stay distinct', () => {
  assert.match(render(), /<td>0<\/td><td>5<\/td>/)
  assert.match(render(), /<td>Unavailable<\/td><td>Undefined<\/td>/)
  assert.match(render({ rows: [{ values: [NaN, Infinity] }] }), /<td>Unavailable<\/td><td>Unavailable/)
})

test('unitless and ambiguous tables are withheld', () => {
  for (const change of [{ unit: '' }, { series: [] }, { series: [{ label: 'X' }, { label: 'X' }] }]) {
    assert.match(render(change), /role="alert"/)
  }
})

test('legend uses distinct SVG shapes with visible labels and no buttons', () => {
  const html = render()
  assert.match(html, /aria-label="Series"/)
  assert.match(html, /<span>Lined<\/span>.*<span>Plain<\/span>/)
  assert.equal(new Set(Array.from(html.matchAll(/ d="([^"]+)"/g), m => m[1])).size, 2)
  assert.doesNotMatch(html, /<button/)
})

test('native disclosure lists supplied provenance, source and zero seed only', () => {
  const html = render()
  for (const label of ['Fixture workbook', 'Stationery', 'Sample', 'Draft', 'Workbook', 'By shelf', 'Fixture time']) {
    assert.ok(html.includes(label))
  }
  assert.match(html, /<summary>Measurement details<\/summary>/)
  assert.match(html, /Random seed<\/dt><dd>0</)
  assert.doesNotMatch(html, /excluded/)
  assert.doesNotMatch(render({ provenance: null }), /<details/)
})

test('untrusted text is escaped in descriptions, metadata and table labels', () => {
  const input = '<script>unsafe</script>'
  const html = render({ description: input, source: input, provenance: { study: input }, rows: [{ label: input }] })
  assert.doesNotMatch(html, /<script>/)
  assert.equal(html.match(/&lt;script&gt;/g).length, 4)
})
