import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { matchingStudies, inventoryScopes, filterVersions, toggleVersion, displayValue } from '../src/features/models/registry.js'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { VersionHistory, ModelMetadata, IntegrityPanel } = await vite.ssrLoadModule('/src/features/models/RegistryPanels.jsx')
const render = (component, props) => renderToStaticMarkup(createElement(component, props))
const rows = ['Notebook', 'Pencil', 'Folder'].map(version => ({ version }))

test('study filter intersects with trimmed search and handles no matches', () => {
  const all = matchingStudies('', 'all')
  assert.equal(all.length, 3)
  for (const task of all) assert.deepEqual(matchingStudies('', task.id), [task])
  assert.equal(matchingStudies(' HEART ', 'all')[0].id, 'heart')
  assert.deepEqual(matchingStudies('heart', 'diabetes'), [])
})

test('hospital inventory includes only its own local scope and no management action', () => {
  for (const label of ['Hospital A', 'Hospital B', 'Hospital C']) {
    const scopes = inventoryScopes({ role: 'hospital', label })
    assert.deepEqual(scopes, ['Global models released to this site', label + ' local models'])
  }
  assert.deepEqual(inventoryScopes({ role: 'admin' }), ['Planned global models'])
  assert.doesNotMatch(render(VersionHistory), /Manage versions/)
  assert.match(render(VersionHistory, { admin: true }), /disabled="">Manage versions/)
})

test('missing metadata is explicit and technical identifiers use code', () => {
  const html = render(ModelMetadata, { study: 'Stationery', scope: 'Test' })
  assert.equal(html.match(/Unavailable/g).length, 7)
  assert.equal(displayValue('   '), 'Unavailable')
  assert.equal(displayValue(0), '0')
  const id = 'Notebook'.repeat(40)
  assert.ok(render(ModelMetadata, { record: { hash: id } }).includes('<code>' + id + '</code>'))
})

test('disconnected, empty, loading and error states exclude stale rows', () => {
  for (const [state, pattern] of [['disconnected', /disconnected/], ['error', /role="alert"/], ['loading', /Loading version history/]]) {
    const html = render(VersionHistory, { state, rows })
    assert.match(html, pattern)
    assert.doesNotMatch(html, /Notebook/)
  }
  assert.match(render(VersionHistory, { state: 'available' }), /No versions/)
})

test('isolated stationery fixtures render, filter and permit at most two selections', () => {
  const html = render(VersionHistory, { state: 'available', rows })
  for (const row of rows) assert.ok(html.includes(row.version))
  assert.deepEqual(filterVersions(rows, ' PEN '), [rows[1]])
  const pair = toggleVersion(toggleVersion([], rows[0]), rows[1])
  assert.deepEqual(toggleVersion(pair, rows[2]), rows.slice(0, 2))
  assert.deepEqual(toggleVersion(pair, rows[0]), [rows[1]])
})

test('integrity and download remain unavailable', () => {
  const html = render(IntegrityPanel)
  assert.match(html, /Verification not performed/)
  assert.equal(html.match(/disabled=/g).length, 2)
})
