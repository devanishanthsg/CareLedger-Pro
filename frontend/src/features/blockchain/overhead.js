import { isRecord, named, validateMeasurement } from '../../utils/measurements.js'

const count = n => Number.isSafeInteger(n) && n >= 0
const fields = ['definition', 'experiment', 'source', 'operation', 'validators', 'workload',
  'configuration', 'interval', 'scope']
const fixed = [...fields, 'windowMs', 'sampleCount', 'algorithm', 'study', 'distribution', 'kind',
  'start', 'end', 'population', 'statisticMethod']

// Each panel represents one controlled measurement window. Never pool windows.
function compatible(panel, item) {
  return isRecord(item) && fixed.every(key => !(key in item) || item[key] === panel[key])
}

function read(input, metric) {
  if (input == null) return null
  if (!isRecord(input) || (input.metric !== undefined && input.metric !== metric) ||
      input.bounds != null || input.undefined === true) return NaN
  const result = validateMeasurement({ ...input, metric })
  return result.status === 'valid' ? result.value : result.status === 'missing' ? null : NaN
}

const row = (label, value) => ({ label, values: [value] })
const invalid = message => ({ message })

function latency(panel) {
  if (panel.operation !== 'Transaction confirmation' || panel.start !== 'Submission' ||
      panel.end !== 'Finality' || panel.population !== 'Confirmed') {
    return invalid('Submission and application acceptance do not establish confirmed finality.')
  }
  const rows = []
  let previous = 0
  if (panel.statistics != null) {
    if (!isRecord(panel.statistics) || !named(panel.statisticMethod) || panel.observed !== true ||
        !compatible(panel, panel.statistics)) return invalid('Observed percentile method and window required.')
    for (const key of ['Median', 'P95', 'P99']) {
      const observation = panel.statistics[key]
      const value = read(observation, 'Latency')
      if (observation != null && (!compatible(panel, observation) || observation.sampleCount !== panel.sampleCount ||
          observation.outcome !== 'Confirmed' || !Number.isFinite(value) || value < previous)) {
        return invalid('Check confirmed sample counts, timing units and percentile order.')
      }
      if (value !== null) previous = value
      rows.push(row(key, value))
    }
  }
  let confirmed = 0
  for (const [index, item] of panel.points.entries()) {
    if (!['Confirmed', 'Submitted', 'Accepted', 'Failed', 'Timed out', 'Pending'].includes(item.outcome)) {
      return invalid('Unknown confirmation state.')
    }
    const success = item.outcome === 'Confirmed'
    if (success) confirmed++
    rows.push(row('Observation ' + (index + 1) + ' · ' + item.outcome,
      success ? read(item, 'Latency') : null))
  }
  if (confirmed > panel.sampleCount) return invalid('More confirmed observations than the declared sample.')
  return { rows, description: 'Submission to finality · confirmed sample only. Unconfirmed attempts have no latency.' +
    (panel.statistics ? ' Method · ' + panel.statisticMethod : '') }
}

function verification(panel) {
  const hash = panel.kind === 'hash'
  if (!hash && !['Audit record verification', 'Audit integrity validation', 'Defined audit verification'].includes(panel.operation)) {
    return invalid('Specify the audit verification operation.')
  }
  if (hash && (!named(panel.algorithm) || panel.operation !== 'Model hash verification')) {
    return invalid('Hash algorithm and verification operation required.')
  }
  if (panel.sampleCount !== panel.points.length) return invalid('Verification sample count does not match the observations.')
  const rows = []
  for (const [index, item] of panel.points.entries()) {
    const outcome = item.outcome === undefined && hash ? 'Unknown' : item.outcome
    if (!['Successful', 'Failed', 'Incomplete', 'Unknown'].includes(outcome)) return invalid('Invalid verification outcome.')
    const size = hash ? read(item.size, 'Data size') : null
    if (hash && !Number.isFinite(size)) return invalid('Supply a valid artifact size in bytes.')
    const label = (hash ? size + ' bytes · ' : '') + 'Check ' + (index + 1) + ' · ' + outcome
    rows.push({ ...row(label, outcome === 'Incomplete' ? null : read(item, 'Duration')), size })
  }
  if (hash) rows.sort((a, b) => a.size - b.size)
  return { rows, description: hash
    ? panel.algorithm + ' · Grouped by artifact size. Timing cannot establish accuracy or clinical reliability.'
    : 'Elapsed time does not establish integrity. Incomplete spans are omitted.' }
}

function storage(panel) {
  const heights = new Set()
  const rows = []
  for (const point of panel.points) {
    if (!count(point.height) || heights.has(point.height)) return invalid('Distinct block heights required.')
    heights.add(point.height)
    const size = read(point.size, 'Data size')
    const change = read(point.change, 'Blockchain storage growth')
    if (Number.isNaN(size) || Number.isNaN(change)) return invalid('Invalid absolute or signed byte measurement.')
    rows.push({ height: point.height, label: String(point.height) + (named(point.event) ? ' · ' + point.event : ''),
      values: [size, change] })
  }
  if (rows.filter(r => r.values[0] !== null).length !== panel.sampleCount) return invalid('Check the recorded snapshot count.')
  return { rows: rows.sort((a, b) => a.height - b.height),
    description: 'Absolute ledger bytes by block height. The table lists supplied signed changes. Pruning can reduce usage.' }
}

export function overheadRows(panel) {
  if (!isRecord(panel) || !fields.every(k => named(panel[k])) || !count(panel.sampleCount) || !panel.sampleCount ||
      !Number.isFinite(panel.windowMs) || panel.windowMs <= 0 || !Array.isArray(panel.points) ||
      !Array.from(panel.points).every(item => compatible(panel, item))) {
    return invalid('Missing or incompatible provenance, workload, configuration or measurement window.')
  }
  const build = { latency, audit: verification, hash: verification, storage }
  if (!Object.hasOwn(build, panel.kind)) return invalid('Unsupported operation.')
  const data = build[panel.kind](panel)
  if (data.message) return data
  if (data.rows.some(r => Number.isNaN(r.values[0]))) return invalid('Invalid timing value or unit.')
  return data
}
