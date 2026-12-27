export const tabs = ['Transactions', 'Blocks', 'Verification']

// Display columns only. Future adapters must supply authorized, redacted display values.
export const histories = {
  Transactions: {
    title: 'Transaction history',
    fields: ['Transaction identifier', 'Block height', 'Event category', 'Training session reference',
      'Training round reference', 'Finalization status', 'Confirmation time'],
    filter: 'Event category',
  },
  Blocks: {
    title: 'Block history',
    fields: ['Block identifier', 'Block height', 'Block timestamp', 'Previous-block reference', 'Transaction count'],
    filter: 'Block height',
  },
}

export function cell(value) {
  if (typeof value === 'string' && value.trim()) return value
  return Number.isFinite(value) ? String(value) : 'Unavailable'
}

export function filterRecords(rows, history, query, filter) {
  const term = query.trim().toLowerCase()
  return rows.filter(row => (!filter || cell(row[history.filter]) === filter) &&
    history.fields.some(field => cell(row[field]).toLowerCase().includes(term)))
}

export function nextTab(index, key) {
  switch (key) {
    case 'Home': return 0
    case 'End': return tabs.length - 1
    case 'ArrowRight': return (index + 1) % tabs.length
    case 'ArrowLeft': return (index + tabs.length - 1) % tabs.length
    default: return null
  }
}
