import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { tabs, histories, nextTab, filterRecords, cell } from '../src/features/blockchain/explorer.js'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { default: RecordHistory, RecordDetails } = await vite.ssrLoadModule('/src/features/blockchain/RecordHistory.jsx')
const { default: VerificationPanel } = await vite.ssrLoadModule('/src/features/blockchain/VerificationPanel.jsx')
const render = (component, props) => renderToStaticMarkup(createElement(component, props))

test('three explorer tabs wrap and support Home and End', () => {
  assert.deepEqual(tabs, ['Transactions', 'Blocks', 'Verification'])
  assert.equal(nextTab(2, 'ArrowRight'), 0)
  assert.equal(nextTab(0, 'ArrowLeft'), 2)
  assert.equal(nextTab(1, 'Home'), 0)
  assert.equal(nextTab(1, 'End'), 2)
  assert.equal(nextTab(1, 'Tab'), null)
})

for (const history of Object.values(histories)) {
  // Stationery strings exercise display slots only.
  const rows = ['Notebook', 'Pencil'].map((name, i) => ({
    [history.fields[0]]: name, [history.filter]: i ? 'Wood' : 'Paper',
  }))
  test(history.title + ' filters and searches only display fields', () => {
    assert.deepEqual(filterRecords(rows, history, ' NOTE ', 'Paper'), [rows[0]])
    assert.deepEqual(filterRecords(rows, history, 'note', 'Wood'), [])
    assert.deepEqual(filterRecords(rows, history, '', ''), rows)
  })
  test(history.title + ' has scoped headers and selected details', () => {
    const html = render(RecordHistory, { history, state: 'available', rows })
    for (const text of ['<caption>', 'scope="row"', 'scope="col"', 'Pencil', 'Notebook']) assert.ok(html.includes(text))
    const details = render(RecordDetails, { history, record: rows[1] })
    for (const field of history.fields) assert.ok(details.includes(field))
    assert.match(details, /Pencil/)
    assert.doesNotMatch(details, /Notebook/)
    assert.match(details, /Unavailable/)
  })
  test(history.title + ' suppresses stale rows when unavailable', () => {
    for (const [state, pattern] of [['loading', /Loading history/], ['error', /role="alert"/], ['disconnected', /Network not connected/]]) {
      const html = render(RecordHistory, { history, state, rows })
      assert.match(html, pattern)
      assert.doesNotMatch(html, /Pencil/)
    }
    assert.match(render(RecordHistory, { history, state: 'available' }), /No records available/)
  })
}

test('missing values stay distinct from zero', () => {
  for (const value of [undefined, null, ' ', NaN, {}]) assert.equal(cell(value), 'Unavailable')
  assert.equal(cell(0), '0')
})

test('verification shows only unavailable evidence and a disabled action', () => {
  const html = render(VerificationPanel)
  assert.equal(html.match(/<dd>Unavailable/g).length, 4)
  assert.match(html, /Not performed/)
  assert.match(html, /disabled=/)
})
