import { useId, useRef } from 'react'
import { Badge, Button } from '../../components/ui/Controls'

const fields = {
  id: 'Event ID', time: 'Timestamp (UTC)', category: 'Category', actor: 'Actor or hospital',
  description: 'Description', outcome: 'Outcome', integrity: 'Integrity',
}
const details = { ...fields, training: 'Training ID', version: 'Model version',
  transaction: 'Transaction ID', source: 'Provenance' }

function Inspect({ row }) {
  const dialog = useRef(null)
  const title = useId()
  return <>
    <Button size="small" variant="outline" aria-haspopup="dialog" aria-label={'Inspect event ' + row.id}
      onClick={() => dialog.current.showModal()}>Inspect</Button>
    <dialog ref={dialog} aria-labelledby={title}>
      <h2 id={title}>Event details</h2>
      <Button size="small" onClick={() => dialog.current.close()}>Close</Button>
      <dl>{Object.entries(details).map(([key, label]) =>
        <div key={key}><dt>{label}</dt><dd>{row[key]}</dd></div>)}</dl>
      <p>Transaction references and operation outcomes alone do not prove integrity.</p>
    </dialog>
  </>
}

export function RecordTable({ items }) {
  return <div className="audit-scroll" tabIndex={0} role="region" aria-label="Scrollable audit records">
    <table>
      <caption>Authorized activity · Read only</caption>
      <thead><tr>{Object.values(fields).map(label => <th scope="col" key={label}>{label}</th>)}
        <th scope="col">Details</th></tr></thead>
      <tbody>{items.map((row, index) => <tr key={index}>
        {Object.entries(fields).map(([key, label]) => <td key={key} data-label={label}>
          {key === 'integrity' ? <Badge variant={row.integrity === 'Verified' ? 'success' :
            row.integrity === 'Verification failed' ? 'error' : 'neutral'}>{row.integrity}</Badge> : row[key]}
        </td>)}
        <td><Inspect row={row} /></td>
      </tr>)}</tbody>
    </table>
  </div>
}

export function Pagination({ page, pages, change }) {
  return <nav aria-label="Audit pages" className="audit-actions">
    <Button variant="outline" disabled={page <= 1} onClick={() => change(page - 1)}>Previous</Button>
    {pages > 0 && <span>Page {page} of {pages}</span>}
    <Button variant="outline" disabled={page >= pages} onClick={() => change(page + 1)}>Next</Button>
  </nav>
}
