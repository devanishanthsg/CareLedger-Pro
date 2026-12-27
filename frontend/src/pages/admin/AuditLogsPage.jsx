import { useState } from 'react'
import { Button, Card, StatCard } from '../../components/ui/Controls'
import { EmptyState, ErrorState, LoadingState } from '../../components/feedback/States'
import { blank, choices, invalidRange, present, selectPage, timestamp } from '../../features/audit/records'
import { Pagination, RecordTable } from '../../features/audit/RecordTable'
import '../../styles/audit.css'

const labels = { category: 'Event category', hospital: 'Hospital', outcome: 'Operation outcome', integrity: 'Integrity status' }

function Summary({ rows, securityEvents }) {
  const count = status => rows?.filter(row => row.integrity === status).length
  const security = !rows ? undefined : !rows.length ? 0 :
    Number.isSafeInteger(securityEvents) && securityEvents >= 0 ? securityEvents : undefined
  return <section className="audit-summary" aria-label="Audit summary">
    <StatCard label="Total audit records" value={rows?.length} />
    <StatCard label="Verified audit records" value={count('Verified')} />
    <StatCard label="Integrity alerts" value={count('Verification failed')} />
    <StatCard label="Security events" value={security} />
  </section>
}

export default function AuditLogsPage({ state = 'disconnected', records, syncedAt, securityEvents, onRetry }) {
  const [draft, edit] = useState(blank)
  const [filters, apply] = useState(blank)
  const [requested, change] = useState(1)
  const rows = state === 'available' && Array.isArray(records) ? Array.from(records, present) : null
  const invalid = invalidRange(draft)
  const result = selectPage(rows ?? [], filters, requested)
  const bind = key => ({ value: draft[key], onChange: event => edit({ ...draft, [key]: event.target.value }) })
  function update(next) {
    edit(next)
    apply(next)
    change(1)
  }

  let feedback = <EmptyState message="Audit records are unavailable until a source is connected." />
  if (state === 'loading') feedback = <LoadingState message="Loading audit records…" />
  if (state === 'error' || (state === 'available' && !rows)) {
    feedback = <ErrorState message="Audit records could not be loaded." onRetry={onRetry} />
  }
  if (rows) feedback = result.count ? <RecordTable items={result.items} /> :
    <EmptyState message={rows.length ? 'No matching records. Try clearing the filters.' : 'No records in this source.'} />

  return <div className="audit">
    <span className="eyebrow">Administrator · Read only</span>
    <h1>Audit logs</h1>
    <div className="audit-source">
      <div>
        <h2>{rows ? 'Audit source connected' : state === 'disconnected' ? 'Audit source disconnected' : 'Audit source unavailable'}</h2>
        <p>Last successful synchronization · {timestamp(syncedAt)}</p>
      </div>
      <Button disabled aria-describedby="audit-help">Export records</Button>
    </div>
    <Summary rows={rows} securityEvents={securityEvents} />
    <Card as="section">
      <h2>Find activity</h2>
      <p id="audit-help">{!rows && 'Filters require a connected audit source. '}Export is disabled pending approval.</p>
      <form onSubmit={event => { event.preventDefault(); if (!invalid) update(draft) }}>
        <fieldset disabled={!rows} aria-label="Audit filters" aria-describedby="audit-help">
          <label className="field">Search records<input type="search" placeholder="Event ID, actor or description" {...bind('search')} /></label>
          {Object.entries(choices).map(([key, options]) => <label className="field" key={key}>
            {labels[key]}<select {...bind(key)}><option value="">All</option>
              {options.map(option => <option key={option}>{option}</option>)}</select>
          </label>)}
          {['from', 'to'].map(key => <label className="field" key={key}>
            {key === 'from' ? 'From' : 'To'} (UTC)
            <input type="date" {...bind(key)} aria-invalid={invalid} aria-describedby={invalid ? 'audit-range' : undefined} />
          </label>)}
          {invalid && <p id="audit-range" role="alert">Enter valid dates with the start on or before the end.</p>}
          <div className="audit-actions">
            <Button type="submit" disabled={!rows || invalid}>Apply filters</Button>
            <Button variant="outline" disabled={!rows} onClick={() => update(blank)}>Clear filters</Button>
          </div>
        </fieldset>
      </form>
    </Card>
    <Card as="section">
      <h2>Event history</h2>
      <p>Operation success alone does not establish integrity.</p>
      {rows && <p role="status">{result.count} matching records</p>}
      {feedback}
      <Pagination {...result} change={change} />
    </Card>
  </div>
}
