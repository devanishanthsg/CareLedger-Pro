import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { displayEvidence, formatMeasure, methodsFor, scopesFor } from '../src/features/analytics/measures.js'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { default: Results } = await vite.ssrLoadModule('/src/features/analytics/Results.jsx')

// Nonclinical stationery classification fixtures only.
const view = { study: 'Stationery', distribution: 'IID', scope: 'Overall', category: 'Model performance' }
const metadata = {
  'Prediction task': view.study, 'Dataset version': 'Paper', 'Evaluation split identifier': 'Shelf',
  'Positive class definition': 'Pencil', 'Partition strategy': 'IID', 'Random seed': 0,
  'Training configuration': 'Test', 'Model version': 'Notebook', 'Evaluation scope': view.scope,
  'Metric definitions': 'Test fractions',
}
const records = methodsFor(view.scope).map(method => ({
  method, category: view.category, metadata,
  values: { Accuracy: { value: 0, unit: '0–1' }, Recall: { value: 0.375, unit: '0–1' } },
}))
const render = props => renderToStaticMarkup(createElement(Results, { view, records, state: 'available', ...props }))

test('missing, undefined and zero readings stay distinct', () => {
  assert.equal(formatMeasure(null, 'ms'), 'Unavailable')
  assert.equal(formatMeasure({ undefined: true, unit: '0–1' }, '0–1'), 'Undefined')
  assert.equal(formatMeasure({ value: 0, unit: 'bytes' }, 'bytes'), '0')
})

test('scales and units cannot be silently interchanged', () => {
  for (const value of [-1, 2, Infinity, '0', NaN]) {
    assert.equal(formatMeasure({ value, unit: '0–1' }, '0–1'), 'Unavailable')
  }
  assert.equal(formatMeasure({ value: 50, unit: '%' }, '0–1'), 'Unavailable')
  assert.equal(formatMeasure({ value: 50, unit: '%' }, '%'), '50')
  assert.equal(formatMeasure({ value: 1, unit: 's' }, 'ms'), 'Unavailable')
})

test('comparable fixture rows render all methods, zero and scoped headers', () => {
  const html = render({})
  for (const text of ['Local-only', 'Centralized', 'Federated', 'scope="row"', 'scope="col"', '>0</span>', '>0.375</span>']) {
    assert.ok(html.includes(text))
  }
})

test('mismatched or missing scientific context withholds the comparison', () => {
  for (const key of ['Prediction task', 'Evaluation split identifier', 'Dataset version', 'Positive class definition',
    'Partition strategy', 'Random seed', 'Evaluation scope', 'Metric definitions']) {
    const altered = { ...records[1], metadata: { ...metadata, [key]: 'Other' } }
    assert.equal(displayEvidence(view, [records[0], altered]), null)
    assert.doesNotMatch(render({ records: [records[0], altered] }), /0\.375/)
  }
  assert.equal(displayEvidence(view, [{ ...records[0], metadata: {} }]), null)
  assert.equal(displayEvidence(view, [records[0], records[0]]), null)
})

test('changed selections and nonavailable states hide old measurements', () => {
  for (const change of [{ scope: 'Hospital A' }, { study: 'Paper' }, { distribution: 'Non-IID' }, { category: 'Audit overhead' }]) {
    assert.doesNotMatch(render({ view: { ...view, ...change } }), /0\.375|Notebook/)
  }
  for (const [state, text] of [['empty', 'No approved'], ['loading', 'Loading research'], ['error', 'role="alert"'], ['disconnected', 'disconnected']]) {
    const html = render({ state })
    assert.ok(html.includes(text))
    assert.doesNotMatch(html, /0\.375|Notebook/)
  }
})

test('site and global views limit the methods presented', () => {
  for (const label of ['Hospital A', 'Hospital B', 'Hospital C']) {
    assert.deepEqual(scopesFor({ role: 'hospital', label }), [label, 'Authorized global'])
    assert.deepEqual(methodsFor(label), ['Local-only', 'Federated'])
  }
  assert.deepEqual(methodsFor('Authorized global'), ['Federated'])
})

test('audit and resource fixtures show units with supplied zero values', () => {
  for (const [category, name, unit] of [['Audit overhead', 'Transaction throughput', 'transactions/s'], ['Resource efficiency', 'Peak memory usage', 'bytes']]) {
    const html = render({ view: { ...view, category }, records: [{ ...records[0], category, values: { [name]: { unit, value: 0 } } }] })
    assert.ok(html.includes(name + ' (' + unit + ')') && html.includes('>0</span>'))
  }
})
