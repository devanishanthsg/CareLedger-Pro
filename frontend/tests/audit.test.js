import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { canPreview, routes, workspaces } from '../src/routes/routeConfig.js'

import { blank, invalidRange, present, selectPage } from '../src/features/audit/records.js'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { default: Page } = await vite.ssrLoadModule('/src/pages/admin/AuditLogsPage.jsx')
const render = props => renderToStaticMarkup(createElement(Page, props))
const sample = { id: 'Fixture-X', time: new Date('2020-01-02T23:59:59Z'), category: 'System events',
  hospital: 'Hospital B', outcome: 'Succeeded', integrity: 'Pending verification',
  description: '<script>Example</script>', hidden: 'excluded-field' }
const records = [sample, { ...sample, hospital: 'Hospital C', category: 'Hospital management',
  id: 'Other', outcome: 'Failed', integrity: 'Verification failed', time: new Date('2020-01-03') }]
const rows = records.map(present)
const find = filters => selectPage(rows, { ...blank, ...filters }, 1).count

test('administrator only across all four workspaces', () => {
  const route = routes.find(item => item.path === '/admin/audit')
  assert.equal(routes.length, 14)
  assert.deepEqual(workspaces.map(site => canPreview(route, site)), [true, false, false, false])
})

test('disconnected source hides stale records and disables filters, pages and export', () => {
  const html = render({ records })
  assert.match(html, /source disconnected/)
  assert.match(html, /<fieldset disabled/)
  assert.equal(html.match(/<button[^>]*disabled/g).length, 5)
  assert.equal(html.match(/<dd>Unavailable/g).length, 4)
  assert.doesNotMatch(html, /Fixture-X/)
})

test('connected empty collection shows actual zero counts', () => {
  const html = render({ state: 'available', records: [] })
  assert.equal(html.match(/<dd>0</g).length, 4)
  assert.match(html, /No records in this source/)
  assert.match(html, /disabled[^>]*>Export records/)
})

test('loading, error and malformed collection hide records', () => {
  for (const state of ['loading', 'error']) assert.doesNotMatch(render({ state, records }), /Fixture-X/)
  assert.match(render({ state: 'available', records: {} }), /role="alert"/)
})

test('case-insensitive search excludes private fields and combines with category', () => {
  assert.equal(find({ search: 'fixture-x' }), 1)
  assert.equal(find({ search: 'example', category: 'System events' }), 1)
  assert.equal(find({ search: 'excluded-field' }), 0)
})

test('hospital, outcome and integrity intersect and blank filters restore all', () => {
  assert.equal(find({ hospital: 'Hospital B', integrity: 'Pending verification' }), 1)
  assert.equal(find({ hospital: 'Hospital B', outcome: 'Failed' }), 0)
  assert.equal(find(blank), 2)
})

test('inclusive UTC ranges reject reversed or impossible dates and missing timestamps', () => {
  assert.equal(find({ from: '2020-01-02', to: '2020-01-02' }), 1)
  assert.equal(find({ from: '2020-01-03' }), 1)
  assert.ok(invalidRange({ from: '2020-02-30' }))
  assert.ok(invalidRange({ from: '2020-01-03', to: '2020-01-02' }))
  assert.equal(selectPage([present(null)], { ...blank, to: '2020-01-02' }, 1).count, 0)
})

test('pagination clamps to page bounds', () => {
  const collection = Array(11).fill(rows[0])
  assert.equal(selectPage(collection, blank, 0).items.length, 10)
  assert.equal(selectPage(collection, blank, 3).items.length, 1)
  assert.equal(selectPage([], blank, 2).pages, 0)
})

test('native labelled details dialog renders escaped display fields only', () => {
  const html = render({ state: 'available', records })
  assert.match(html, /<dialog aria-labelledby="([^"]+)"><h2 id="\1">Event details/)
  assert.match(html, /aria-haspopup="dialog"/)
  assert.match(html, /&lt;script&gt;/)
  assert.doesNotMatch(html, /<script>|excluded-field/)
})

test('malformed values cannot masquerade as evidence', () => {
  const row = present({ id: {}, time: new Date(NaN), integrity: 'Verified', outcome: 'Succeeded', transaction: 'ref' })
  assert.equal(row.id, 'Unavailable')
  assert.equal(row.time, 'Unavailable')
  assert.equal(row.integrity, 'Unknown')
  assert.equal(row.outcome, 'Succeeded')
  assert.equal(present(null).outcome, 'Unknown')
})

test('only explicit confirmation permits verified presentation', () => {
  for (const integrity of ['Verified', 'Verification failed', 'Pending verification', 'Unknown', 'Not applicable']) {
    assert.equal(present({ integrity, evidenceConfirmed: true }).integrity, integrity)
  }
  assert.match(render({ state: 'available', records: [{ integrity: 'Verified', evidenceConfirmed: true }] }), />Verified<\/small>/)
})
