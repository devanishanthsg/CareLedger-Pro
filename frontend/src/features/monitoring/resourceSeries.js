import { isRecord, named, validateMeasurement } from '../../utils/measurements.js'

const labels = ['source', 'experiment', 'definition', 'workload', 'configuration', 'environment',
  'protocol', 'scope']
const controls = ['metric', 'unit', 'cpuBasis', 'memoryBasis', 'level', 'definition', 'scope',
  'workload', 'configuration', 'environment', 'protocol', 'durationMs', 'cadenceMs', 'source',
  'study', 'distribution', 'mode']
const positive = n => Number.isSafeInteger(n) && n > 0
const reject = message => ({ message })
export const toMiB = bytes => bytes / 1048576

// Elapsed milliseconds are relative to the beginning of the supplied observation window.
export function resourceSeries(panel) {
  if (!isRecord(panel) || !labels.every(k => named(panel[k])) ||
      (panel.comparisonDesign != null && !named(panel.comparisonDesign)) ||
      !['Process', 'System'].includes(panel.level) || !positive(panel.durationMs) ||
      (panel.cadenceMs != null && !positive(panel.cadenceMs))) {
    return reject('Supply the measurement scope, definition, protocol and observation window.')
  }
  const cpu = panel.metric === 'CPU utilization'
  const validDefinition = cpu
    ? panel.unit === '%' && ['capacity', 'summed-cores'].includes(panel.cpuBasis) && panel.memoryBasis == null
    : panel.metric === 'Memory consumption' && panel.unit === 'bytes' &&
      ['Resident', 'Virtual'].includes(panel.memoryBasis) && panel.cpuBasis == null
  if (!validDefinition) return reject('Unsupported measurement definition or unit.')
  const { points } = panel
  if (!Array.isArray(points) || !points.length) return reject('No resource samples available.')
  if (points.length > 500) return reject('Select a smaller window of at most 500 observations.')
  const times = new Set()
  const rows = []
  for (const point of points) {
    if (!isRecord(point) || controls.concat('experiment').some(key => key in point && point[key] !== panel[key])) {
      return reject('Inconsistent measurement conditions.')
    }
    const { elapsedMs } = point
    if (!Number.isSafeInteger(elapsedMs) || elapsedMs < 0 || elapsedMs > panel.durationMs || times.has(elapsedMs)) {
      return reject('Each sample requires a distinct elapsed time inside the window.')
    }
    times.add(elapsedMs)
    const result = validateMeasurement({ metric: panel.metric, cpuBasis: panel.cpuBasis, unit: panel.unit,
      value: point.value, undefined: point.undefined })
    if (result.status === 'invalid') return reject(result.explanation)
    const value = result.status === 'undefined' ? 'undefined' : result.value
    rows.push({ elapsedMs, label: String(elapsedMs), values: [value] })
  }
  rows.sort((a, b) => a.elapsedMs - b.elapsedMs)
  const observed = rows.filter(row => Number.isFinite(row.values[0]))
  if (!observed.length) return reject('No defined measurements in this window.')
  if (panel.sampleCount !== undefined && panel.sampleCount !== observed.length) return reject('Sample count mismatch.')
  const samples = observed.map(r => r.values[0])
  const peak = Math.max(...samples)
  const latest = observed.at(-1)
  const { mean } = panel
  if (mean != null && (!isRecord(mean) || !['Sample mean', 'Time-weighted mean'].includes(mean.method) ||
      mean.unit !== panel.unit || !Number.isFinite(mean.value) || mean.value < Math.min(...samples) ||
      mean.value > peak || mean.sampleCount !== samples.length ||
      (mean.method === 'Time-weighted mean' ? !named(mean.weighting) : mean.weighting != null))) {
    return reject('Mean requires a compatible unit, population and averaging protocol.')
  }
  const display = n => cpu ? n : toMiB(n)
  for (const row of observed) {
    const raw = row.values[0]
    row.peak = raw === peak
    if (row.peak) row.label += ' · Observed peak'
    row.values[0] = display(raw)
    if (!cpu) row.intervals = [raw + ' bytes']
  }
  return { panel, rows, sampleCount: samples.length, latest, peak: display(peak),
    mean: mean && display(mean.value), unit: cpu ? '%' : 'MiB' }
}

// Small multiples share a domain only after the entire comparison passes.
export function comparison(panels) {
  if (!Array.isArray(panels) || !panels.length || panels.length > 4) return reject('Supply one to four runs.')
  const series = Array.from(panels, resourceSeries)
  const problem = series.find(item => item.message)
  if (problem) return problem
  const first = panels[0]
  if (panels.length > 1 && (new Set(panels.map(p => p.experiment)).size !== panels.length ||
      panels.some(p => controls.some(key => p[key] !== first[key]) ||
        !named(p.comparisonDesign) || p.comparisonDesign !== first.comparisonDesign ||
        p.mean?.method !== first.mean?.method || p.mean?.weighting !== first.mean?.weighting))) {
    return reject('Comparison withheld. Check definitions, workload, environment, timing and study design.')
  }
  const ceiling = first.cpuBasis === 'capacity' ? 100 : Math.max(...series.map(item => item.peak)) || 1
  return { series, ceiling }
}
