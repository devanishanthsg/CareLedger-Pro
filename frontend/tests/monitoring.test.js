import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { canPreview, routes, workspaces } from '../src/routes/routeConfig.js'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { Measurement, Service, Provenance } = await vite.ssrLoadModule('/src/features/monitoring/Telemetry.jsx')
const { default: Page } = await vite.ssrLoadModule('/src/pages/admin/SystemMonitoringPage.jsx')
const render = (component, props) => renderToStaticMarkup(createElement(component, props))
const page = render(Page)

test('only administrator previews monitoring among four workspaces', () => {
  const route = routes.find(item => item.path === '/admin/monitoring')
  assert.equal(routes.length, 14)
  assert.deepEqual(workspaces.map(site => canPreview(route, site)), [true, false, false, false])
  assert.equal(canPreview(route, null), false)
})

test('absent and invalid readings never become zero or success', () => {
  for (const value of [null, undefined, NaN, Infinity, -1, '0', false, 101]) {
    assert.match(render(Measurement, { unit: '%', value }), /<dd>Unavailable<\/dd>/)
  }
})

test('measured zero and explicit units survive rendering', () => {
  for (const unit of ['%', 'ms', 'MB', 'GB', 's']) {
    assert.ok(render(Measurement, { value: 0, unit }).includes('<dd>0<small> ' + unit + '</small>'))
  }
  assert.match(render(Measurement, { value: 150, unit: 'MB' }), /150<small> MB/)
})

test('service status distinguishes missing integration from unknown health', () => {
  assert.equal(page.match(/>Not connected<\/small>/g).length, 5)
  for (const status of ['Available', 'Degraded', 'Unavailable', 'Unknown']) {
    assert.ok(render(Service, { status }).includes('>' + status + '<'))
  }
  assert.match(render(Service, { status: '<script>' }), />Unknown</)
})

test('unverified or invalid timestamps are withheld', () => {
  assert.doesNotMatch(page, /<time/)
  assert.doesNotMatch(render(Provenance, { verifiedAt: new Date(0) }), /<time/)
  assert.doesNotMatch(render(Provenance, { state: 'available', verifiedAt: new Date(NaN) }), /<time/)
})

test('verified timestamp and supplied freshness render with escaped source', () => {
  const html = render(Provenance, { state: 'available', verifiedAt: new Date(0),
    source: '<fixture>', freshness: 'Stale' })
  assert.match(html, /1970-01-01T00:00:00.000Z/)
  assert.match(html, /&lt;fixture&gt;/)
  assert.match(html, />Stale</)
  for (const state of ['error', 'loading']) {
    assert.doesNotMatch(render(Provenance, { state, source: 'fixture' }), /fixture/)
  }
})

test('policy is separate from ten unavailable measurements', () => {
  assert.equal(page.match(/<dd>Unavailable<\/dd>/g).length, 12)
  const policy = page.split('monitor-policy')[1].split('</section>')[0]
  for (const limit of ['3 GB', '4 GB', '1 GB', '700 MB', 'Local CPU', '₹0']) assert.ok(policy.includes(limit))
  assert.doesNotMatch(policy, /class="stat"/)
})

test('refresh stays disabled with an explanation', () => {
  assert.match(page, /<button[^>]*disabled[^>]*>Refresh<\/button>/)
  assert.match(page, /aria-describedby="refresh-note"/)
})
