import { useRef, useState } from 'react'
import { Button, Input } from '../../components/ui/Controls'
import { EmptyState, ErrorState, LoadingState } from '../../components/feedback/States'
import { cell, filterRecords } from './explorer'

export function RecordDetails({ history, record }) {
  return <section id="record-details" aria-label="Selected record" aria-live="polite">
    <h3>Record details</h3>
    <dl>{history.fields.map(field => <div key={field}>
      <dt>{field}</dt><dd><code>{cell(record[field])}</code></dd>
    </div>)}</dl>
  </section>
}

function RecordTable({ history, rows }) {
  const [selected, select] = useState(null)
  const columns = history.fields.slice(0, 3)
  return <>
    <div className="ledger-table" role="region" aria-label={history.title} tabIndex={0}>
      <table>
        <caption>{history.title} · Select an identifier to inspect details</caption>
        <thead><tr>{columns.map(field => <th key={field} scope="col">{field}</th>)}</tr></thead>
        <tbody>{rows.map((row, index) => <tr key={index}>
          <th scope="row">
            <button type="button" aria-expanded={row === selected}
              aria-controls={row === selected ? 'record-details' : undefined}
              onClick={() => select(row === selected ? null : row)}>
              <code>{cell(row[columns[0]])}</code>
            </button>
          </th>
          {columns.slice(1).map(field => <td key={field}>{cell(row[field])}</td>)}
        </tr>)}</tbody>
      </table>
    </div>
    {rows.includes(selected) && <RecordDetails history={history} record={selected} />}
  </>
}

export default function RecordHistory({ history, state = 'disconnected', rows = [] }) {
  const [query, setQuery] = useState('')
  const [filter, setFilter] = useState('')
  const search = useRef(null)
  const available = state === 'available'
  const records = available ? rows : []
  const visible = filterRecords(records, history, query, filter)
  const options = [...new Set(records.map(row => cell(row[history.filter])))]

  function reset() {
    setQuery('')
    setFilter('')
    search.current.focus()
  }

  let content = <EmptyState message="Network not connected. History is unavailable." />
  if (state === 'loading') content = <LoadingState message="Loading history…" />
  if (state === 'error') content = <ErrorState message="History could not be loaded." />
  if (available) {
    content = visible.length
      ? <RecordTable key={JSON.stringify([query, filter])} history={history} rows={visible} />
      : <EmptyState message={records.length ? 'No records match. Reset filters to see all records.' : 'No records available.'} />
  }

  return <>
    <h2>{history.title}</h2>
    <div className="ledger-filters">
      <Input ref={search} type="search" label="Search records" placeholder="Identifier or reference"
        value={query} disabled={!available} onChange={event => setQuery(event.target.value)} />
      <label className="field">{history.filter}
        <select value={filter} disabled={!available} onChange={event => setFilter(event.target.value)}>
          <option value="">All</option>
          {options.map(option => <option key={option} value={option}>{option}</option>)}
        </select>
      </label>
      <Button variant="outline" disabled={!available} onClick={reset}>Reset filters</Button>
    </div>
    {content}
  </>
}
