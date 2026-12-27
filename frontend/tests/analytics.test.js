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
const { workspaces } = await vite.ssrLoadModule('/src/routes/routeConfig.js')
const classification = { calculation: 'class-counts', average: 'binary', positiveClass: 'Pencil' }
const matrix = { labels: ['Pencil', 'Pen'], axes: ['actual', 'predicted'], counts: [[0, 2], [3, 0]], sampleCount: 5 }
const records = methodsFor(view.scope).map(method => ({
  method, category: view.category, metadata, matrix,
  experiment: method, lineage: 'Paper', protocol: 'Shelf', trainingData: 'Desk', partitionRecipe: 'Shuffle',
  values: {
    Accuracy: { value: 0, unit: '0–1', calculation: 'correct/total' },
    Recall: { ...classification, value: 0.375, unit: '0–1' },
  },
}))
const render = props => renderToStaticMarkup(createElement(Results, {
  view, records, workspace: workspaces[0], state: 'available', ...props,
}))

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

const single = (values, changes) => render({ records: [{ ...records[0], values, ...changes }] })
const recall = records[0].values.Recall

test('scoped scores alone do not authorize hospital sample counts', () => {
  const workspace = workspaces[1]
  const scope = workspace.label
  const show = countsApproved => render({ workspace, view: { ...view, scope },
    records: [{ ...records[0], countsApproved, metadata: { ...metadata, 'Evaluation scope': scope } }] })
  assert.doesNotMatch(show(undefined), /Evaluation samples|Actual class/)
  assert.match(show(true), /Evaluation samples/)
  assert.match(render({ records: Array(5).fill(records[0]) }), /four runs/)
  assert.match(single({}, { matrix: { labels: Array(501).fill('Paper') } }), /500 observations/)
})

test('PR-AUC still renders supplied average precision and trapezoidal summaries', () => {
  for (const calculation of ['average-precision', 'trapezoidal']) {
    assert.match(single({ 'PR-AUC': { ...recall, calculation } }), /PR-AUC<\/th><td>0.375<\/td>/)
  }
  assert.doesNotMatch(single({ 'PR-AUC': { ...recall, calculation: 'roc-integral' } }), /0\.375/)
})

test('full fractional axis, exact accessible scores and equivalent percentages', () => {
  const html = render({ records: records.map((row, i) => i ? row : {
    ...row, values: { ...row.values, Recall: { ...recall, unit: '%', value: 37.5 } },
  }) })
  assert.match(html, /score-axis.*>0<.*>0.25<.*>0.5<.*>0.75<.*>1</)
  assert.equal(html.match(/<td>0.375<\/td>/g).length, 3)
  assert.equal(html.split('</table>')[0].match(/<td>0<\/td>/g).length, 3)
  assert.match(html, /aria-hidden="true".*x="37.5%"/)
})

test('summary metrics use supplied definitions and preserve undefined versus absent AUC', () => {
  const values = { Precision: recall, 'F1-score': recall, 'ROC-AUC': { undefined: true } }
  assert.match(single(values), /ROC-AUC<\/th><td>Undefined.*PR-AUC<\/th><td>Unavailable/)
  const html = single({ ...values, 'ROC-AUC': { ...recall, calculation: 'roc-integral' } })
  assert.equal(html.match(/<td>0.375<\/td>/g).length, 3)
  assert.doesNotMatch(html, /<polyline|winner/i)
})

test('invalid scores, mislabeling and class mismatch never reach the plot', () => {
  for (const patch of [{ value: 2 }, { metric: 'Precision' }, { positiveClass: 'Pen' }, { unit: 's' }]) {
    assert.doesNotMatch(single({ Recall: { ...recall, ...patch } }), /score-track|0\.375/)
  }
})

test('all three methods must agree on conditions with sufficient evidence', () => {
  for (const patch of [{ protocol: 'Drawer' }, { lineage: null }, { metadata: {
    ...metadata, 'Training configuration': 'Other',
  } }]) {
    const html = render({ records: [...records.slice(0, 2), { ...records[2], ...patch }] })
    assert.match(html, /Incompatible experiments|Insufficient evidence/)
    assert.doesNotMatch(html, /score-track|0\.375|Evaluation samples/)
  }
})

test('bounds are normalized with visible method and invalid intervals withheld', () => {
  const bounds = { lower: 20, upper: 50, unit: '%', method: 'Fixture interval', level: 0.9 }
  const html = single({ Recall: { ...recall, bounds } })
  assert.match(html, /0.2–0.5 · Fixture interval · level 0.9/)
  assert.match(html, /x1="20%" x2="50%"/)
  assert.doesNotMatch(single({ Recall: { ...recall, bounds: { ...bounds, lower: 90 } } }), /0\.375|score-track/)
})

test('matrix uses declared axis order, real zeros, row headers and checked totals', () => {
  assert.match(single({}), /Evaluation samples · 5.*Actual class.*Predicted · Pencil.*scope="row">Pencil<\/th><td>0<\/td><td>2/)
  assert.match(single({}, { matrix: { ...matrix, axes: ['predicted', 'actual'] } }),
    /Predicted class.*Actual · Pen.*scope="row">Pen<\/th><td>3<\/td><td>0/)
  for (const patch of [{ labels: [] }, { sampleCount: 4 }, { counts: [[-1]] }]) {
    assert.doesNotMatch(single({}, { matrix: { ...matrix, ...patch } }), /Evaluation samples/)
  }
})

test('hospital evidence requires the selected site or a permitted global method', () => {
  const site = (workspace, scope, method) => render({ workspace, view: { ...view, scope },
    records: [{ ...records[0], method, metadata: { ...metadata, 'Evaluation scope': scope } }] })
  for (const workspace of workspaces.slice(1)) {
    assert.match(site(workspace, workspace.label, 'Local-only'), /0\.375/)
    assert.match(site(workspace, 'Authorized global', 'Federated'), /0\.375/)
    for (const scope of ['Overall', 'Authorized global', ...workspaces.slice(1).map(w => w.label)]) {
      if (scope !== workspace.label) assert.doesNotMatch(site(workspace, scope, 'Local-only'), /Notebook|0\.375|Pencil/)
    }
  }
  assert.doesNotMatch(render({ workspace: undefined }), /Notebook|0\.375/)
})
