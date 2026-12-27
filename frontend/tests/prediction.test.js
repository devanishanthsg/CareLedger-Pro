import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { predictionTasks } from '../src/features/prediction/tasks.js'
import { validDefinition, validateField, canSubmit } from '../src/features/prediction/validation.js'

// Synthetic stationery examples stay in this test module.
const count = { key: 'sheets', type: 'number', label: 'Sheets', required: true }
const color = { key: 'color', type: 'select', label: 'Color', options: ['Blue', 'Red'], required: true }
const fields = [count, color]
const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { default: Form, PredictionField } = await vite.ssrLoadModule('/src/features/prediction/PredictionForm.jsx')
const { PredictionResult } = await vite.ssrLoadModule('/src/features/prediction/PredictionPanels.jsx')
const render = (component, props) => renderToStaticMarkup(createElement(component, props))

test('three distinct studies with guidance and no clinical inputs', () => {
  assert.deepEqual(predictionTasks.map(task => task.id), ['diabetes', 'heart', 'readmission'])
  for (const task of predictionTasks) assert.ok(task.title && task.guidance && task.path && !task.fields)
})

test('missing or malformed definitions fail closed', () => {
  for (const fields of [undefined, null, {}, [], [null], Array(1), [count, count],
    [{ ...count, key: '__proto__' }], [{ ...count, label: {} }], [{ ...count, type: 'text' }],
    [{ ...color, options: [] }], [{ ...color, options: [null] }], [{ ...color, required: 'yes' }]]) {
    assert.equal(validDefinition(fields), false)
    const markup = render(Form, { fields, modelReady: true, onSubmit() {} })
    assert.match(markup, /disabled/)
    assert.doesNotMatch(markup, /<input|<select/)
    assert.match(markup, fields == null ? /Inputs are unavailable/ : /Invalid input definition/)
  }
})

test('numeric and categorical fields render with labels and linked errors', () => {
  const markup = render(Form, { fields, modelReady: true, onSubmit() {} })
  assert.match(markup, /type="number"/)
  assert.match(markup, /<select/)
  assert.match(markup, /<option value="Blue">Blue/)
  for (const field of fields) {
    const html = render(PredictionField, { field, error: 'Choose a value' })
    const id = html.match(/for="([^"]+)"/)[1]
    assert.ok(html.includes('id="' + id + '"') && html.includes('aria-invalid="true"'))
    assert.ok(html.includes('aria-describedby="' + id + '-error"') && html.includes('id="' + id + '-error"'))
  }
})

test('categorical labels are independent of the accepted form values', () => {
  const field = { ...color, options: ['Blue', { value: 'ink-2', label: 'Ruby red' }] }
  const html = render(Form, { fields: [field], modelReady: true, onSubmit() {} })
  assert.match(html, /<option value="ink-2">Ruby red<\/option>/)
  assert.equal(validateField(field, 'ink-2'), '')
  assert.ok(validateField(field, 'Ruby red'))
  for (const invalid of [{ label: 'Red' }, { value: 'ink-3' }, { value: 'Blue', label: 'Duplicate' },
    { value: ' ', label: 'Blank' }, { value: 'ink-2', label: 'Duplicate code' }]) {
    assert.equal(validDefinition([{ ...field, options: [...field.options, invalid] }]), false)
  }
})

test('required values, finite numbers and allowed choices', () => {
  for (const field of fields) assert.match(validateField(field, '  '), /required/)
  assert.equal(validateField({ ...count, required: false }, ''), '')
  for (const value of ['0', '-2.5', '1e3']) assert.equal(validateField(count, value), '')
  for (const value of ['1x', 'Infinity', '1e999', false]) assert.ok(validateField(count, value))
  assert.ok(validateField(color, 'Other'))
  assert.equal(validateField(color, 'Red'), '')
})

test('submission needs a valid definition, ready model and callback', () => {
  const submit = () => {}
  assert.equal(canSubmit(fields, true, submit), true)
  assert.equal(canSubmit(fields, false, submit), false)
  assert.equal(canSubmit(fields, true), false)
  assert.equal(canSubmit(null, true, submit), false)
  assert.match(render(Form, { fields }), /disabled/)
})

test('result states never display stale content outside verified state', () => {
  for (const state of ['empty', 'loading', 'error', 'unknown']) {
    assert.doesNotMatch(render(PredictionResult, { state, verifiedContent: 'Sample text' }), /Sample text/)
  }
  assert.match(render(PredictionResult, { state: 'verified', verifiedContent: 'Sample text' }), /Sample text/)
  assert.match(render(PredictionResult), /No result/)
})
