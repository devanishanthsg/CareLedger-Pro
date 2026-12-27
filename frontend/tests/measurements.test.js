import test from 'node:test'
import assert from 'node:assert/strict'
import { validateMeasurement as check, normalizeUnit, validateMatrix, validateProvenance,
  compareExperiments } from '../src/features/analytics/measures.js'

// Synthetic stationery classification only.
const score = { metric: 'Precision', calculation: 'class-counts', average: 'binary',
  positiveClass: 'Pencil', unit: 'fraction', value: 0 }
const measure = changes => check({ ...score, ...changes })
const operational = (metric, value, unit, cpuBasis) => check({ metric, value, unit, cpuBasis })

test('fractions, percentages and existing display scale normalize explicitly', () => {
  assert.equal(measure({ unit: '%', value: 25 }).value, 0.25)
  assert.equal(measure({ unit: '0–1', value: 1 }).value, 1)
  assert.equal(measure({ unit: '%', value: 1 }).value, 0.01)
  assert.equal(measure({ unit: undefined }).code, 'unit')
  assert.equal(measure({ unit: 'ms' }).code, 'unit')
})

test('classification domains reject strings and nonfinite or out-of-range readings', () => {
  for (const value of ['0', false, NaN, Infinity, -Infinity, -0.1, 1.01]) {
    assert.equal(measure({ value }).status, 'invalid')
  }
  assert.equal(measure({ value: 101, unit: '%' }).code, 'range')
})

test('zero is genuine, absent differs from mathematically undefined', () => {
  assert.equal(check(score).value, 0)
  assert.equal(check(null).status, 'missing')
  assert.equal(measure({ value: null }).status, 'missing')
  assert.equal(measure({ value: null, undefined: true }).status, 'undefined')
  assert.equal(measure({ undefined: true }).status, 'invalid')
})

test('class calculation metadata is required where applicable', () => {
  for (const metric of ['Precision', 'Recall', 'F1-score']) {
    assert.equal(measure({ metric }).status, 'valid')
    assert.equal(measure({ metric, positiveClass: '' }).code, 'definition')
    assert.equal(measure({ metric, average: 'macro', classSet: 'All supplies' }).status, 'valid')
    assert.equal(measure({ metric, average: null }).status, 'invalid')
  }
  assert.equal(check({ metric: 'Accuracy', calculation: 'correct/total', value: 0, unit: '%' }).value, 0)
  assert.equal(measure({ metric: 'ROC-AUC', calculation: 'roc-integral' }).status, 'valid')
  assert.equal(measure({ metric: 'PR-AUC', calculation: 'area' }).code, 'definition')
})

const matrix = { labels: ['Pen', 'Pencil'], axes: ['actual', 'predicted'], counts: [[0, 1], [2, 0]], sampleCount: 3 }
test('matrix labels, dimensions, orientation and total are explicit', () => {
  assert.equal(validateMatrix(matrix).total, 3)
  assert.equal(validateMatrix({ ...matrix, axes: ['predicted', 'actual'] }).total, 3)
  for (const change of [{ labels: ['A', ' A '] }, { axes: ['actual', 'actual'] }, { axes: null },
    { counts: [[1], [2]] }, { sampleCount: 4 }, { counts: [[1, -1], [2, 1]] },
    { counts: [[0.5, 0.5], [2, 0]] }, { counts: [[0, '1'], [2, 0]] }]) {
    assert.equal(validateMatrix({ ...matrix, ...change }).status, 'invalid')
  }
})

test('duration and latency are nonnegative with explicit conversion', () => {
  for (const metric of ['Duration', 'Latency']) {
    assert.equal(normalizeUnit(metric, 0.5, 's').value, 500)
    assert.equal(operational(metric, -1, 'ms').code, 'range')
    assert.equal(operational(metric, Number.MAX_VALUE, 's').code, 'range')
    assert.equal(operational(metric, 0, 'ms').value, 0)
  }
})

test('only signed ledger growth permits negative byte changes', () => {
  for (const metric of ['Data size', 'Communication overhead', 'Memory consumption']) {
    assert.equal(operational(metric, 0, 'bytes').value, 0)
    for (const n of [-1, 0.1, Number.MAX_SAFE_INTEGER + 1]) assert.equal(operational(metric, n, 'bytes').code, 'range')
    assert.equal(operational(metric, 1, 'MB').code, 'unit')
  }
  assert.equal(operational('Blockchain storage growth', -2, 'bytes').value, -2)
})

test('CPU basis controls the permitted range', () => {
  const cpu = 'CPU utilization'
  assert.equal(operational(cpu, 120, '%', 'capacity').code, 'range')
  assert.equal(operational(cpu, 120, '%', 'summed-cores').value, 120)
  assert.equal(operational(cpu, 1, '%').code, 'definition')
  assert.equal(operational(cpu, -1, '%', 'summed-cores').code, 'range')
})

test('supplied bounds have a method, units, valid domains and ordering', () => {
  const interval = { method: 'Fixture range', lower: 0, upper: 50, unit: '%' }
  assert.equal(measure({ bounds: interval }).bounds.upper, 0.5)
  for (const bad of [{ lower: 55 }, { upper: NaN }, { lower: -1 }, { unit: 'bytes' }, { method: '' }]) {
    assert.equal(measure({ bounds: { ...interval, ...bad } }).code, 'bounds')
  }
})

const run = { task: 'Stationery', dataset: 'Catalog', population: 'Shelf', experiment: 'Trial',
  method: 'Federated', trainingData: 'Warehouse', model: 'Draft', lineage: 'Sorter', seed: 0,
  partition: 'IID', partitionRecipe: 'Shuffle', protocol: 'Fixed holdout',
  configuration: 'Same settings', measurement: score }
const other = { ...run, model: 'Revision', experiment: 'Repeat' }
const compare = (changes = {}, variable = 'model', seedMode = 'matched') =>
  compareExperiments([run, { ...other, ...changes }], { variable, seedMode })

test('provenance includes seed zero and rejects missing controlled dimensions', () => {
  assert.equal(validateProvenance(run).status, 'valid')
  for (const key of Object.keys(run)) {
    const result = compare({ [key]: undefined })
    assert.equal(result.status, 'insufficient-evidence', key)
    assert.ok(result.explanation)
  }
})

test('version comparison checks study, dataset, evaluation and training conditions', () => {
  assert.equal(compare().status, 'compatible')
  for (const key of ['task', 'dataset', 'population', 'protocol', 'configuration', 'trainingData', 'lineage']) {
    assert.equal(compare({ [key]: 'Different' }).status, 'incompatible')
  }
  assert.equal(compare({ model: run.model }).code, 'contrast')
  assert.equal(compare({ measurement: { ...score, unit: '%' } }).status, 'compatible')
})

test('missing or undefined result cannot support a comparison', () => {
  for (const measurement of [{ ...score, value: null }, { ...score, value: null, undefined: true }]) {
    assert.equal(compare({ measurement }).status, 'insufficient-evidence')
  }
})

test('different metrics, class conventions and PR integration methods are withheld', () => {
  for (const change of [{ positiveClass: 'Pen' }, { metric: 'Recall' }, { average: 'micro', classSet: 'Pens' }]) {
    assert.equal(compare({ measurement: { ...score, ...change } }).code, 'definition')
  }
  const pr = { ...score, metric: 'PR-AUC', calculation: 'average-precision' }
  assert.equal(compareExperiments([{ ...run, measurement: pr },
    { ...other, measurement: { ...pr, calculation: 'trapezoidal' } }],
  { variable: 'model', seedMode: 'matched' }).code, 'definition')
})

test('method contrast allows documented local subsets and aligned pooled training data', () => {
  const local = { ...run, method: 'Local-only', trainingData: 'Box', subsetOf: 'Warehouse' }
  const pooled = { ...other, method: 'Centralized', partition: 'Not applicable', partitionRecipe: undefined }
  const design = { variable: 'method', seedMode: 'matched' }
  assert.equal(compareExperiments([local, pooled, run], design).status, 'compatible')
  assert.equal(compareExperiments([{ ...local, subsetOf: null }, run], design).status, 'insufficient-evidence')
  assert.equal(compareExperiments([run, { ...pooled, trainingData: 'Other' }], design).code, 'trainingData')
  assert.equal(compare({ method: 'Centralized' }).code, 'method')
})

test('partition is a declared contrast only with distinct recipes', () => {
  const split = { partition: 'Non-IID', partitionRecipe: 'Grouped' }
  assert.equal(compare(split, 'partition').status, 'compatible')
  assert.equal(compare(split).code, 'partition')
  assert.equal(compare({ partition: 'Non-IID' }, 'partition').code, 'partition')
})

test('round comparison requires a single federated trajectory', () => {
  const first = { ...run, round: 0 }
  const next = { ...run, round: 1, model: 'Revision' }
  const design = { variable: 'round', seedMode: 'matched' }
  assert.equal(compareExperiments([first, next], design).status, 'compatible')
  assert.equal(compareExperiments([first, { ...next, experiment: 'Other' }], design).code, 'round')
  assert.equal(compare({}, 'round').status, 'insufficient-evidence')
})

test('individual and matched designs distinguish unpaired seeds', () => {
  assert.equal(compare({ seed: 2 }).status, 'incompatible')
  assert.equal(compare({ seed: 2 }, 'model', 'individual').status, 'insufficient-evidence')
  assert.equal(compare({}, 'model', 'individual').status, 'compatible')
})

test('aggregated seed comparison is order independent and immutable', () => {
  const aggregate = Object.freeze({ ...run, seed: undefined, seeds: Object.freeze([5, 0]), summary: 'Mean',
    measurement: Object.freeze({ ...score }) })
  const design = { variable: 'model', seedMode: 'aggregate' }
  const checkPair = changes => compareExperiments([aggregate, { ...aggregate, model: 'Revision', ...changes }], design)
  assert.equal(checkPair({ seeds: [0, 5] }).status, 'compatible')
  assert.equal(checkPair({ seeds: [0, 6] }).code, 'unmatched')
  assert.equal(checkPair({ summary: 'Median' }).code, 'unmatched')
  assert.equal(checkPair({ seeds: [5, 5] }).code, 'seeds')
  assert.deepEqual(aggregate.seeds, [5, 0])
})

test('unavailable denominators and required classes cannot become zero', () => {
  for (const change of [{ denominator: 0 }, { classesPresent: false }]) {
    assert.equal(measure({ ...change, value: null }).status, 'undefined')
    assert.equal(measure(change).status, 'invalid')
  }
  assert.equal(validateProvenance({ ...run, measurement: { ...score, average: null } }).field, 'definition')
})

test('interval levels must be fractions and agree across arms', () => {
  const bounds = { method: 'Fixture interval', level: 0.9, lower: 0, upper: 1, unit: 'fraction' }
  assert.equal(measure({ bounds: { ...bounds, level: 90 } }).code, 'bounds')
  const a = { ...run, measurement: { ...score, bounds } }
  const b = { ...other, measurement: { ...score, bounds: { ...bounds, level: 0.95 } } }
  assert.equal(compareExperiments([a, b], { variable: 'model', seedMode: 'matched' }).code, 'definition')
})

test('malformed inputs never produce a comparable decision', () => {
  for (const input of [null, false, '1', [], {}, 42, new Array(2)]) {
    assert.notEqual(validateMatrix(input).status, 'valid')
    assert.notEqual(check(input).status, 'valid')
    assert.equal(compareExperiments(input, { variable: 'model', seedMode: 'matched' }).status, 'insufficient-evidence')
    assert.equal(compareExperiments([run, other], input).code, 'design')
  }
})
