import { isRecord, named, validateMeasurement } from '../../utils/measurements.js'

const categories = ['Frontend', 'Project', 'Blockchain', 'Dependencies', 'Generated artifacts', 'Cache']
const fields = ['category', 'basis', 'baseline', 'definition', 'scope', 'source', 'mode', 'study', 'distribution', 'fullFootprint']
const reject = message => ({ message })
const time = n => Number.isSafeInteger(n) && n >= 0

function bytes(input, metric) {
  if (input == null) return null
  if (!isRecord(input) || input.unit !== 'bytes' || input.bounds != null ||
      (input.metric !== undefined && input.metric !== metric)) return NaN
  const result = validateMeasurement({ ...input, metric })
  if (result.status === 'invalid') return NaN
  return result.status === 'undefined' ? 'undefined' : result.value
}

export function diskRows(panel) {
  if (!isRecord(panel) || !categories.includes(panel.category) || !['Logical', 'Allocated'].includes(panel.basis) ||
      !['baseline', 'definition', 'source', 'scope', 'experiment'].every(key => named(panel[key]))) {
    return reject('Specify the storage boundary, size definition, baseline and measurement provenance.')
  }
  if (!Array.isArray(panel.points) || !panel.points.length) return reject('No recorded intervals.')
  if ([panel.source, panel.definition, panel.baseline, panel.experiment, panel.study].some(value =>
    typeof value === 'string' && /[\\/]/.test(value))) return reject('Use public storage labels without paths.')
  if (panel.points.length > 500) return reject('Select at most 500 storage intervals.')
  const rows = []
  const compatible = item => fields.concat('experiment').every(k => !(k in item) || item[k] === panel[k])
  for (const point of panel.points) {
    if (!isRecord(point) || !compatible(point) ||
        [point.size, point.change].some(item => isRecord(item) && !compatible(item))) {
      return reject('Storage scope, baseline or definition changed.')
    }
    const { startMs, endMs } = point
    if (!time(startMs) || !time(endMs) || startMs >= endMs) return reject('Supply increasing elapsed interval endpoints.')
    const change = bytes(point.change, 'Disk storage growth')
    const size = bytes(point.size, 'Data size')
    if (Number.isNaN(change) || Number.isNaN(size)) return reject('Check signed byte changes and nonnegative end sizes.')
    rows.push({ label: startMs + '–' + endMs + ' ms', startMs, endMs, values: [change, size] })
  }
  rows.sort((a, b) => a.startMs - b.startMs)
  if (rows.some((r, i) => i && r.startMs < rows[i - 1].endMs)) return reject('Overlapping or duplicate storage intervals.')
  return { panel, rows }
}

export function diskComparison(group) {
  if (!group.length || group.length > 4) return reject('Select one to four storage runs.')
  const runs = group.map(diskRows)
  const error = runs.find(r => r.message)
  if (error) return error
  const first = runs[0]
  if (new Set(group.map(p => p.experiment)).size !== group.length || runs.some(({ panel, rows }) =>
    fields.some(key => panel[key] !== first.panel[key]) || rows.length !== first.rows.length ||
    rows.some((r, i) => r.startMs !== first.rows[i].startMs || r.endMs !== first.rows[i].endMs))) {
    return reject('Comparison withheld. Use distinct runs with matching scope, size basis, baseline and intervals.')
  }
  return { runs, maximum: Math.max(0, ...runs.flatMap(run => run.rows.map(r =>
    Number.isFinite(r.values[0]) ? Math.abs(r.values[0]) : 0))) }
}

// Policy applies only to the entire declared logical footprint at the latest interval end.
export function footprintPolicy({ panel, rows }) {
  const size = rows.at(-1).values[1]
  if (panel.basis !== 'Logical' || panel.scope !== 'Overall' || panel.fullFootprint !== true ||
      !Number.isFinite(size)) return null
  const compare = limit => size > limit ? 'above' : size === limit ? 'at' : 'below'
  if (panel.category === 'Frontend') return compare(700000000) + ' the 700 MB frontend allocation'
  if (panel.category === 'Project') return compare(3000000000) + ' the 3 GB target and ' +
    compare(4000000000) + ' the 4 GB working limit'
  return null
}
