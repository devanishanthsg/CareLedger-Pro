import { useId } from 'react'

export function Button({ href, disabled = false, type = 'button', children, onClick, ...props }) {
  if (href && !disabled) {
    return <a {...props} className="button" href={href} onClick={onClick}>{children}</a>
  }
  return (
    <button {...props} className="button" type={type} disabled={disabled} onClick={onClick}>
      {children}
    </button>
  )
}

export function Card({ as: Element = 'div', children, ...props }) {
  return <Element {...props} className="card">{children}</Element>
}

export function StatCard({ label, value, unit }) {
  return (
    <Card>
      <dl className="stat">
        <dt>{label}</dt>
        <dd>{value == null ? 'Unavailable' : [value, unit].join(' ').trim()}</dd>
      </dl>
    </Card>
  )
}

export function Badge({ children }) {
  return <small className="badge">{children}</small>
}

export function Input({ label, id, error, ...props }) {
  const generatedId = useId()
  const fieldId = id || generatedId
  const description = [props['aria-describedby'], error && fieldId + '-error'].filter(Boolean).join(' ')
  return (
    <div className="field">
      <label htmlFor={fieldId}>{label}</label>
      <input {...props} id={fieldId} aria-invalid={error ? true : undefined}
        aria-describedby={description || undefined} />
      {error && <span id={fieldId + '-error'} role="alert">{error}</span>}
    </div>
  )
}
