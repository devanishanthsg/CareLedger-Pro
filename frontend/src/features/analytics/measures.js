import { workspaces } from '../../routes/routeConfig.js'

// Public entry for future experiment adapters. Legacy display rows lack full provenance.
export { validateMeasurement, validateMatrix, normalizeUnit, validateBounds } from '../../utils/measurements.js'
export { validateProvenance, compareExperiments } from '../../utils/comparison.js'

export const distributions = ['IID', 'Non-IID']
export const measures = {
  'Model performance': [
    ['Accuracy', '0–1'], ['Precision', '0–1'], ['Recall', '0–1'],
    ['F1-score', '0–1'], ['ROC-AUC', '0–1'], ['PR-AUC', '0–1'],
  ],
  'Audit overhead': [
    ['Transaction confirmation latency', 'ms'], ['Transaction throughput', 'transactions/s'],
    ['Artifact verification time', 'ms'], ['Merkle proof verification time', 'ms'],
    ['Blockchain storage growth', 'bytes'],
  ],
  'Resource efficiency': [
    ['Training duration', 's'], ['CPU utilization', '%'], ['Peak memory usage', 'bytes'],
    ['Communication volume', 'bytes'], ['Disk consumption', 'bytes'],
  ],
}

export function scopesFor(workspace) {
  if (workspace.role === 'admin') {
    return ['Overall', ...workspaces.filter(item => item.role === 'hospital').map(item => item.label)]
  }
  return workspace.role === 'hospital' ? [workspace.label, 'Authorized global'] : []
}

export function methodsFor(scope) {
  if (scope === 'Authorized global') return ['Federated']
  return scope === 'Overall' ? ['Local-only', 'Centralized', 'Federated'] : ['Local-only', 'Federated']
}

// Display conventions only. An adapter must supply authorized, verified evidence.
export function formatMeasure(reading, unit) {
  if (!reading || reading.unit !== unit) return 'Unavailable'
  if (reading.undefined === true) return 'Undefined'
  const value = reading.value
  if (!Number.isFinite(value) || value < 0 || (unit === '0–1' && value > 1) ||
      (unit === '%' && value > 100)) return 'Unavailable'
  return String(value)
}

export const provenance = [
  'Prediction task', 'Dataset version', 'Evaluation split identifier', 'Positive class definition',
  'Partition strategy', 'Random seed', 'Training configuration', 'Model version',
  'Evaluation scope', 'Metric definitions',
]

export function displayEvidence(view, rows) {
  if (!Array.isArray(rows) || !rows.length) return null
  const allowed = methodsFor(view.scope)
  const seen = new Set()
  for (const row of rows) {
    const meta = row?.metadata
    if (!meta || !allowed.includes(row.method) || seen.has(row.method) ||
        row.category !== view.category || meta['Prediction task'] !== view.study ||
        meta['Partition strategy'] !== view.distribution || meta['Evaluation scope'] !== view.scope) return null
    seen.add(row.method)
    for (const key of provenance) {
      const value = meta[key]
      if (!(key === 'Random seed' && Number.isInteger(value)) &&
          !(typeof value === 'string' && value.trim())) return null
      // Models and training procedures can differ across comparison arms.
      if (key !== 'Model version' && key !== 'Training configuration' &&
          value !== rows[0].metadata[key]) return null
    }
  }
  return rows
}
