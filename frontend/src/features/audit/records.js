import { workspaces } from '../../routes/routeConfig.js'

export const choices = {
  category: ['Authentication events', 'Hospital management', 'Federated training',
    'Model update submission', 'Model version changes', 'Blockchain transactions',
    'Integrity verification', 'System events'],
  hospital: workspaces.filter(site => site.role === 'hospital').map(site => site.label),
  outcome: ['Succeeded', 'Failed', 'Pending', 'Unknown'],
  integrity: ['Verified', 'Verification failed', 'Pending verification', 'Not applicable', 'Unknown'],
}

export const blank = { search: '', category: '', hospital: '', outcome: '', integrity: '', from: '', to: '' }
const text = value => typeof value === 'string' && value.trim() || 'Unavailable'
export const timestamp = date => date instanceof Date && Number.isFinite(date.getTime())
  ? date.toISOString() : 'Unavailable'

// Display only. A future authorized adapter must redact fields and validate evidence upstream.
export function present(item) {
  const row = item ?? {}
  const hospital = choices.hospital.includes(row.hospital) ? row.hospital : ''
  const integrity = choices.integrity.includes(row.integrity) &&
    (row.integrity !== 'Verified' || row.evidenceConfirmed === true) ? row.integrity : 'Unknown'
  return {
    id: text(row.id), time: timestamp(row.time), hospital, actor: hospital || text(row.actor),
    category: choices.category.includes(row.category) ? row.category : 'Unknown',
    description: text(row.description),
    outcome: choices.outcome.includes(row.outcome) ? row.outcome : 'Unknown',
    integrity, training: text(row.training), version: text(row.version),
    transaction: text(row.transaction), source: text(row.source),
  }
}

function validDay(day) {
  return /^\d{4}-\d{2}-\d{2}$/.test(day) && timestamp(new Date(day)).slice(0, 10) === day
}

export function invalidRange({ from, to }) {
  return Boolean((from && !validDay(from)) || (to && !validDay(to)) || (from && to && from > to))
}

export function selectPage(rows, filters, requested) {
  const { search, from, to } = filters
  const query = search.trim().toLowerCase()
  const matches = invalidRange(filters) ? [] : rows.filter(row => {
    const day = row.time.slice(0, 10)
    if ((from || to) && (row.time === 'Unavailable' || (from && day < from) || (to && day > to))) return false
    return Object.keys(choices).every(key => !filters[key] || row[key] === filters[key]) &&
      [row.id, row.actor, row.category, row.description, row.outcome, row.integrity]
        .some(value => value.toLowerCase().includes(query))
  })
  const pages = Math.ceil(matches.length / 10)
  const page = Math.max(1, Math.min(requested, pages))
  return { page, pages, count: matches.length, items: matches.slice((page - 1) * 10, page * 10) }
}
