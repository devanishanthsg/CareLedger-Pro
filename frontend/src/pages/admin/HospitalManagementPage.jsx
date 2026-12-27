import { useLayoutEffect, useRef, useState } from 'react'
import { Badge, Button, Card, Input, StatCard } from '../../components/ui/Controls'
import { EmptyState, ErrorState, LoadingState } from '../../components/feedback/States'
import WorkspaceIcon from '../../components/common/WorkspaceIcon'
import { demoHospitals } from '../../mocks/hospitals'
import { filterHospitals, participationCounts, toggleParticipation } from '../../features/hospitals/directory'
import '../../styles/hospitals.css'

function HospitalDetails({ site, onChange }) {
  return <section className="site-details" id="site-details" aria-label="Selected hospital">
    <h3>{site.name}</h3>
    <dl>
      <div><dt>Demo identifier</dt><dd><code>{site.id}</code></dd></div>
      <div><dt>Demo participation</dt><dd>{site.enabled ? 'Enabled' : 'Disabled'}</dd></div>
      <div><dt>Backend connection</dt><dd>Not connected</dd></div>
      <div><dt>Dataset availability</dt><dd>Unavailable</dd></div>
      <div><dt>Model availability</dt><dd>Unavailable</dd></div>
    </dl>
    <Button onClick={onChange}>{site.enabled ? 'Disable' : 'Enable'} demo participation</Button>
  </section>
}

function Directory({ sites, selected, select, clear, change }) {
  if (!sites.length) return <EmptyState message="No hospitals match your search and filter.">
    <Button variant="outline" onClick={clear}>Clear filters</Button>
  </EmptyState>

  return <ul className="site-list">{sites.map(site => {
    const active = selected === site.id
    return <li key={site.id}>
      <button className="site-row" aria-expanded={active} aria-controls={active ? 'site-details' : undefined}
        onClick={() => select(active ? null : site.id)}>
        <WorkspaceIcon name="/admin/hospitals" />
        <span>{site.name}<small>Demo ID · <code>{site.id}</code></small></span>
        <Badge variant={site.enabled ? 'info' : 'neutral'}>{site.enabled ? 'Enabled' : 'Disabled'}</Badge>
        <span aria-hidden="true">{active ? '−' : '+'}</span>
      </button>
      {active && <HospitalDetails site={site} onChange={() => change(site)} />}
    </li>
  })}</ul>
}

export default function HospitalManagementPage() {
  const [sites, setSites] = useState(demoHospitals)
  const [query, setQuery] = useState('')
  const [filter, setFilter] = useState('all')
  const [selected, select] = useState(null)
  const [pending, setPending] = useState(undefined)
  const [notice, setNotice] = useState('')
  const dialog = useRef(null)
  const search = useRef(null)
  // Open only after React commits the correct accessible title and description.
  useLayoutEffect(() => {
    if (pending !== undefined) dialog.current?.showModal()
  }, [pending])
  if (sites == null) return <LoadingState message="Loading demonstration directory…" />
  if (!Array.isArray(sites)) return <ErrorState message="The local directory could not be read." />

  const counts = participationCounts(sites)
  const matches = filterHospitals(sites, query, filter)

  function clear() {
    setQuery('')
    setFilter('all')
    select(null)
    search.current.focus()
  }

  function request(site) {
    setPending(site)
  }

  function confirm() {
    dialog.current.close()
    if (!pending) {
      setSites(demoHospitals)
      clear()
      setNotice('Initial demo settings restored.')
      return
    }
    setSites(toggleParticipation(sites, pending.id))
    setNotice(pending.name + ' demo participation ' + (pending.enabled ? 'disabled.' : 'enabled.'))
    if (filter !== 'all') {
      select(null)
      search.current.focus()
    }
  }

  return <div className="hospitals">
    <h1>Hospital management</h1>
    <p>Explore simulated participation. Changes stay on this page and never affect workspace access.</p>
    <div className="site-counts">
      <StatCard label="Planned hospitals" value={counts.planned} />
      <StatCard label="Demo enabled" value={counts.enabled} />
      <StatCard label="Demo disabled" value={counts.disabled} />
    </div>
    <Card as="section" className="directory">
      <div className="directory-heading">
        <h2>Hospital directory</h2>
        <Button variant="outline" size="small" onClick={() => request(null)}>Reset demo</Button>
      </div>
      <div className="site-filters">
        <Input ref={search} type="search" label="Hospital name or demo ID" placeholder="Search hospitals"
          value={query} onChange={event => { setQuery(event.target.value); select(null) }} />
        <label className="field">Demo participation
          <select value={filter} onChange={event => { setFilter(event.target.value); select(null) }}>
            <option value="all">All hospitals</option>
            <option value="enabled">Enabled</option>
            <option value="disabled">Disabled</option>
          </select>
        </label>
      </div>
      <p className="caption" role="status">{matches.length} of {sites.length} hospitals shown. {notice}</p>
      <Directory sites={matches} selected={selected} select={select} change={request} clear={clear} />
    </Card>
    <div className="registration">
      <Button variant="outline" disabled aria-describedby="registration-note">Register hospital</Button>
      <p id="registration-note">Registration requires a backend connection and approved G03 contracts.</p>
    </div>
    <dialog ref={dialog} onClose={() => setPending(undefined)} aria-labelledby="confirm-title" aria-describedby="confirm-note">
      <h2 id="confirm-title">{pending ? (pending.enabled ? 'Disable' : 'Enable') + ' participation for ' + pending.name + '?' : 'Reset demo participation?'}</h2>
      <p id="confirm-note">{pending ? 'This only changes the local demonstration.' : 'Restore Hospital A and B to enabled and Hospital C to disabled. Search and filters will clear.'}</p>
      <div className="actions">
        <Button variant="outline" onClick={() => dialog.current.close()}>Cancel</Button>
        <Button onClick={confirm}>{pending ? 'Confirm change' : 'Confirm reset'}</Button>
      </div>
    </dialog>
  </div>
}
