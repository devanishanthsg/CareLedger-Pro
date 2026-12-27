// Internal display conventions for plain data. No transport or authenticity assumptions.
export const isRecord = value => value !== null && typeof value === 'object' && !Array.isArray(value)
export const named = value => typeof value === 'string' && value.trim() !== ''
const count = value => Number.isSafeInteger(value) && value >= 0
const scores = ['Accuracy', 'Precision', 'Recall', 'F1-score', 'ROC-AUC', 'PR-AUC']
const signedSizes = ['Blockchain storage growth', 'Disk storage growth']
const sizes = ['Data size', 'Communication overhead', 'Memory consumption', ...signedSizes]

const reasons = {
  valid: 'The supplied value satisfies the declared convention.',
  missing: 'No measurement was supplied.',
  undefined: 'The metric is explicitly undefined.',
  shape: 'Expected a measurement object.',
  number: 'A finite number is required.',
  metric: 'Unsupported measurement type.',
  unit: 'Supply an explicit supported unit for this metric.',
  range: 'The reading falls outside the permitted domain.',
  definition: 'The calculation or class convention is missing or unsupported.',
  bounds: 'Supply ordered, compatible bounds with a documented method.',
  matrix: 'Check the class labels, axes, dimensions and integer counts.',
  total: 'The evaluation count does not match the matrix total.',
}

function decision(code, extra = {}) {
  const status = ['valid', 'missing', 'undefined'].includes(code) ? code : 'invalid'
  return { status, code, explanation: reasons[code], ...extra }
}

export function normalizeUnit(metric, value, unit, cpuBasis) {
  if (!Number.isFinite(value)) return decision('number')
  if (scores.includes(metric)) {
    if (!['fraction', '0–1', '%'].includes(unit)) return decision('unit')
    const scale = unit === '%' ? 100 : 1
    if (value < 0 || value > scale) return decision('range')
    return decision('valid', { value: value / scale, unit: 'fraction' })
  }
  if (metric === 'Duration' || metric === 'Latency') {
    if (!['s', 'ms'].includes(unit)) return decision('unit')
    const ms = unit === 's' ? value * 1000 : value
    if (ms < 0 || !Number.isFinite(ms)) return decision('range')
    return decision('valid', { value: ms, unit: 'ms' })
  }
  if (sizes.includes(metric)) {
    if (unit !== 'bytes') return decision('unit')
    if (!Number.isSafeInteger(value) || (!signedSizes.includes(metric) && value < 0)) {
      return decision('range')
    }
  } else if (metric === 'CPU utilization') {
    if (unit !== '%') return decision('unit')
    if (!['capacity', 'summed-cores'].includes(cpuBasis)) return decision('definition')
    if (value < 0 || (cpuBasis === 'capacity' && value > 100)) return decision('range')
  } else return decision('metric')
  return decision('valid', { value, unit })
}

function defined(m) {
  if (m.metric === 'Accuracy') return m.calculation === 'correct/total'
  const ranking = m.metric === 'ROC-AUC' || m.metric === 'PR-AUC'
  const methods = m.metric === 'PR-AUC' ? ['average-precision', 'trapezoidal'] :
    ranking ? ['roc-integral'] : ['class-counts']
  return methods.includes(m.calculation) &&
    ['binary', 'macro', 'micro', 'weighted'].includes(m.average) &&
    (m.average === 'binary' ? named(m.positiveClass) : named(m.classSet))
}

export function validateBounds(measurement, bounds) {
  if (!isRecord(measurement) || !isRecord(bounds) || !named(bounds.method)) return decision('bounds')
  const { metric, cpuBasis } = measurement
  if (bounds.level !== undefined && (!Number.isFinite(bounds.level) || bounds.level <= 0 || bounds.level >= 1)) {
    return decision('bounds')
  }
  const low = normalizeUnit(metric, bounds.lower, bounds.unit, cpuBasis)
  const high = normalizeUnit(metric, bounds.upper, bounds.unit, cpuBasis)
  const point = normalizeUnit(metric, measurement.value, measurement.unit, cpuBasis)
  if ([low, high, point].some(result => result.status !== 'valid') || low.value > high.value) {
    return decision('bounds')
  }
  return decision('valid', { lower: low.value, upper: high.value, unit: low.unit,
    method: bounds.method, level: bounds.level })
}

export function validateMeasurement(m) {
  if (m == null) return decision('missing')
  if (!isRecord(m)) return decision('shape')
  if (m.undefined === true) return decision(m.value == null && m.bounds == null ? 'undefined' : 'shape')
  if (m.undefined != null && m.undefined !== false) return decision('shape')
  if (scores.includes(m.metric)) {
    if (m.denominator !== undefined && (!Number.isFinite(m.denominator) || m.denominator < 0)) return decision('range')
    if (m.classesPresent !== undefined && typeof m.classesPresent !== 'boolean') return decision('definition')
    if (m.denominator === 0 || m.classesPresent === false) {
      return decision(m.value == null && m.bounds == null ? 'undefined' : 'definition')
    }
  }
  if (m.value == null) return decision('missing')
  if (m.metric === 'Training loss') {
    if (!named(m.calculation) || m.unit !== 'objective units' || m.bounds != null) return decision('definition')
    return Number.isFinite(m.value) ? decision('valid', { value: m.value, unit: m.unit }) : decision('number')
  }
  const result = normalizeUnit(m.metric, m.value, m.unit, m.cpuBasis)
  if (result.status !== 'valid') return result
  if (scores.includes(m.metric) && !defined(m)) return decision('definition')
  if (m.bounds == null) return result
  const bounds = validateBounds(m, m.bounds)
  return bounds.status === 'valid' ? { ...result, bounds } : bounds
}

export function validateMatrix(matrix) {
  if (!isRecord(matrix)) return decision('matrix')
  const { labels, axes, counts, sampleCount } = matrix
  if (!Array.isArray(labels) || labels.length < 2 || !Array.from(labels).every(named) ||
      new Set(labels.map(label => label.trim())).size !== labels.length ||
      !Array.isArray(axes) || axes.length !== 2 || !axes.includes('actual') || !axes.includes('predicted') ||
      !Array.isArray(counts) || counts.length !== labels.length) return decision('matrix')
  let total = 0
  for (const row of counts) {
    if (!Array.isArray(row) || row.length !== labels.length) return decision('matrix')
    for (const cell of row) {
      if (!count(cell) || !count(total + cell)) return decision('matrix')
      total += cell
    }
  }
  if (sampleCount !== undefined && (!count(sampleCount) || sampleCount !== total)) return decision('total')
  return decision('valid', { total })
}
