import { useState } from 'react'
import { Button, Card, Input } from '../../components/ui/Controls'
import { EmptyState, ErrorState, LoadingState } from '../../components/feedback/States'
import { displayValue, filterVersions, toggleVersion } from './registry'

export function ModelMetadata({ study, scope, record }) {
  const fields = [
    ['Prediction task', study], ['Model type', record?.type], ['Model version', record?.version],
    ['Model scope', scope], ['Training round', record?.round], ['Feature schema version', record?.schema],
    ['Artifact size', record?.size], ['Artifact hash', record?.hash], ['Integrity status', record?.integrity],
  ]
  return <dl className="model-fields">{fields.map(([label, value]) =>
    <div key={label}>
      <dt>{label}</dt>
      <dd>{label === 'Artifact hash' && value ? <code>{displayValue(value)}</code> : displayValue(value)}</dd>
    </div>)}</dl>
}

function VersionList({ rows }) {
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState([])
  const visible = filterVersions(rows, query)
  const compared = selected.filter(row => visible.includes(row))
  return <>
    <Input label="Filter versions" type="search" value={query}
      onChange={event => { setQuery(event.target.value); setSelected([]) }} />
    {visible.length ? <ul className="version-list">{visible.map(row =>
      <li key={row.version}>
        <label><input type="checkbox" checked={compared.includes(row)}
          disabled={compared.length === 2 && !compared.includes(row)}
          onChange={() => setSelected(toggleVersion(compared, row))} />
          <code>{row.version}</code>
        </label>
      </li>)}</ul> : <EmptyState message="No matching versions." />}
    <p role="status">{compared.length} of 2 versions selected</p>
    {compared.length > 0 && <>
      <Button variant="outline" onClick={() => setSelected([])}>Clear selection</Button>
      <div className="comparison" role="region" aria-label="Selected versions" tabIndex={0}>
        <table>
          <caption>Version comparison</caption>
          <thead><tr><th scope="col">Version</th><th scope="col">Training round</th><th scope="col">Artifact size</th></tr></thead>
          <tbody>{compared.map(row => <tr key={row.version}>
            <th scope="row"><code>{row.version}</code></th>
            <td>{displayValue(row.round)}</td><td>{displayValue(row.size)}</td>
          </tr>)}</tbody>
        </table>
      </div>
    </>}
  </>
}

export function VersionHistory({ state = 'disconnected', rows = [], admin = false }) {
  let content = <EmptyState message="Version history is unavailable while the registry is disconnected." />
  if (state === 'loading') content = <LoadingState message="Loading version history…" />
  if (state === 'error') content = <ErrorState message="Unable to load version history." />
  if (state === 'available') content = rows.length
    ? <VersionList rows={rows} /> : <EmptyState message="No versions available for this study." />
  return <Card as="section" className="version-history">
    <h2>Version history</h2>
    {content}
    {admin && <Button disabled>Manage versions</Button>}
  </Card>
}

export function IntegrityPanel() {
  return <Card as="section" className="integrity">
    <h2>Artifact integrity</h2>
    <strong>Verification not performed</strong>
    <p>A future verifier would compare the artifact’s SHA-256 hash with a trusted reference.
      A match checks file integrity and cannot establish model accuracy.</p>
    <p>No artifact or verifier is connected.</p>
    <div className="actions">
      <Button disabled>Verify integrity</Button>
      <Button disabled>Download artifact</Button>
    </div>
  </Card>
}
