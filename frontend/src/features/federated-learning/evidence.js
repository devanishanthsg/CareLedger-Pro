import { named, validateMeasurement } from '../../utils/measurements.js'
import { compareExperiments, validateProvenance } from '../../utils/comparison.js'
import { measures } from '../analytics/measures.js'
import { workspaces } from '../../routes/routeConfig.js'

export const sites = workspaces.filter(w => w.role === 'hospital').map(w => w.label)
const score = metric => measures['Model performance'].some(([name]) => name === metric)
const positiveRound = n => Number.isSafeInteger(n) && n > 0
const distinct = list => new Set(list).size === list.length
const populated = list => Array.isArray(list) && list.length > 0 && Array.from(list).every(Boolean)
const ordered = list => [...list].sort((a, b) => a.round - b.round)
const reasons = message => ({ message })

export function historyRows(runs) {
  if (runs?.length > 500) return reasons('Select at most 500 checkpoints.')
  if (!populated(runs)) return reasons('Round measurements unavailable.')
  const first = runs[0]
  const metric = first.measurement?.metric
  const loss = metric === 'Training loss'
  if (!score(metric) && !loss) return reasons('Unsupported measurement.')
  if (!distinct(runs.map(r => r.round))) return reasons('Duplicate rounds are ambiguous.')
  const rows = []
  for (const run of ordered(runs)) {
    const m = run.measurement
    const result = validateMeasurement(m)
    if (run.method !== 'Federated' || validateProvenance(run).status !== 'valid' ||
        !(positiveRound(run.round) || (run.round === 0 && run.initialEvaluation === true && result.status === 'valid')) ||
        result.status === 'invalid') return reasons('Invalid measurement, round or checkpoint evidence.')
    const context = ['task', 'experiment', 'lineage', 'dataset', 'population', 'protocol', 'configuration',
      'trainingData', 'partition', 'partitionRecipe', 'seed']
    if (run.seeds !== undefined || context.some(key => run[key] !== first[key]) ||
        ['metric', 'calculation', 'average', 'positiveClass', 'classSet'].some(key => m[key] !== first.measurement[key])) {
      return reasons('Experiment, population or measurement definition changed.')
    }
    rows.push({ round: run.round, label: String(run.round),
      values: [result.status === 'undefined' ? 'undefined' : result.value] })
  }
  if (!rows.some(row => Number.isFinite(row.values[0]))) return reasons('No defined checkpoints.')
  return { rows, unit: loss ? 'objective units' : 'fraction', metric, calculation: first.measurement.calculation }
}

export function partitionRows(runs) {
  if (runs?.length !== 2 || !populated(runs) || !['IID', 'Non-IID'].every(p => runs.some(r => r.partition === p)) ||
      runs.some(r => r.method !== 'Federated' || !score(r.measurement?.metric) || !positiveRound(r.round)) ||
      runs[0].experiment === runs[1].experiment) return reasons('Two distinct federated partition runs are required.')
  const check = compareExperiments(runs, { variable: 'partition', seedMode: 'matched' })
  if (check.status !== 'compatible') return reasons(check.explanation)
  const readings = runs.map(r => validateMeasurement(r.measurement))
  return { rows: [{ label: runs[0].measurement.metric, values: readings.map(r => r.value),
    bounds: readings.map(r => r.bounds), intervals: readings.map(({ bounds: b }) =>
      b && b.lower + '–' + b.upper + ' · ' + b.method + (b.level == null ? '' : ' · level ' + b.level)) }] }
}

export const statuses = ['Participated', 'Update accepted', 'Update rejected', 'Did not participate', 'Unknown']
export function participation(rounds, columns) {
  if (rounds?.length > 500) return []
  if (!populated(rounds) || !distinct(rounds.map(r => r.round)) || !rounds.every(r => positiveRound(r.round))) return []
  return ordered(rounds).map(({ round, updates }) => ({
    round, cells: columns.map(site => statuses.includes(updates?.[site]) ? updates[site] : 'Unknown'),
  }))
}

// Only use a complete, explicitly authorized acceptance ledger for membership.
export function weightRows(set, rounds) {
  if (set?.entries?.length > sites.length) return null
  if (!set || set.disclosureApproved !== true || set.rule !== 'FedAvg' ||
      typeof set.complete !== 'boolean' || !populated(set.entries)) return null
  const ledger = participation(rounds, sites).find(r => r.round === set.round)
  if (!ledger || ledger.cells.includes('Unknown') || ledger.cells.includes('Participated')) return null
  const accepted = sites.filter((_, i) => ledger.cells[i] === 'Update accepted')
  if (!distinct(set.entries.map(e => e.site)) || set.entries.some(e => !accepted.includes(e.site) ||
      e.round !== set.round || !['fraction', '%'].includes(e.unit) || !Number.isFinite(e.value))) return null
  const rows = set.entries.map(e => ({ label: e.site, values: [e.value / (e.unit === '%' ? 100 : 1)] }))
  if (rows.some(r => r.values[0] < 0 || r.values[0] > 1)) return null
  const sum = rows.reduce((total, row) => total + row.values[0], 0)
  if (set.complete !== (rows.length === accepted.length) || sum > 1 + 1e-9 ||
      (set.complete && Math.abs(sum - 1) > 1e-9)) return null
  return rows
}

const timing = ['Local training', 'Global aggregation', 'Round duration', 'Total training']
const traffic = ['Model download', 'Update upload', 'Round communication', 'Total communication']

// One panel has one definition, boundary, measurement basis and unit.
export function resourceRows(panel) {
  if (panel?.points?.length > 500) return null
  const duration = timing.includes(panel?.kind)
  if (!duration && !traffic.includes(panel?.kind)) return null
  const { kind, points, basis, boundary, definition } = panel
  const total = kind.startsWith('Total ')
  if (!named(definition) || !populated(points) || !distinct(points.map(p => p.round))) return null
  if (duration ? !['Wall clock', 'Summed client processing'].includes(basis) :
    !['Measured', 'Estimated'].includes(basis) || !['Serialized payload', 'Network traffic'].includes(boundary)) return null
  const rows = []
  for (const point of ordered(points)) {
    if (total ? point.round !== undefined : !positiveRound(point.round)) return null
    if (['basis', 'boundary', 'definition', 'kind', 'scope', 'experiment'].some(k =>
      point[k] !== undefined && point[k] !== panel[k])) return null
    const metric = duration ? 'Duration' : 'Communication overhead'
    if (point.metric !== undefined && point.metric !== metric) return null
    const result = validateMeasurement({ ...point, metric })
    if (result.status === 'invalid') return null
    rows.push({ label: total ? 'Supplied total' : 'Round ' + point.round,
      values: [result.status === 'undefined' ? 'undefined' : result.value] })
  }
  return { rows, unit: duration ? 'ms' : 'bytes', description: [basis, !duration && boundary, definition].filter(Boolean).join(' · ') }
}
