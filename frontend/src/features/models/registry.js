import { predictionTasks } from '../prediction/tasks.js'

export function matchingStudies(query, category) {
  const term = query.trim().toLowerCase()
  return predictionTasks.filter(task => (category === 'all' || task.id === category) &&
    task.title.toLowerCase().includes(term))
}

export function inventoryScopes(workspace) {
  if (workspace.role === 'admin') return ['Planned global models']
  if (workspace.role === 'hospital') return ['Global models released to this site', workspace.label + ' local models']
  return []
}

// UI display values only. The caller must supply records already scoped to this study and workspace.
export function displayValue(value) {
  if (typeof value === 'string' && value.trim()) return value
  return Number.isFinite(value) ? String(value) : 'Unavailable'
}

export function filterVersions(rows, query) {
  const term = query.trim().toLowerCase()
  return rows.filter(row => row.version.toLowerCase().includes(term))
}

export function toggleVersion(selected, row) {
  if (selected.includes(row)) return selected.filter(item => item !== row)
  return selected.length < 2 ? [...selected, row] : selected
}
