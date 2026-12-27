import { useId } from 'react'

export function Button({
  href, disabled = false, type = 'button', variant = 'primary', size = 'medium',
  children, onClick, className = '', ...props
}) {
  const classes = `button button--${variant} button--${size} ${className}`
  if (href && !disabled) {
    return <a {...props} className={classes} href={href} onClick={onClick}>{children}</a>
  }
  // Use a native disabled control even for links, without an actionable URL.
  return (
    <button {...props} className={classes} type={type} disabled={disabled}
      onClick={disabled ? undefined : onClick}>
      {children}
    </button>
  )
}

export function Card({ as: Element = 'div', variant = 'default', className = '', ...props }) {
  return <Element {...props} className={`card card--${variant} ${className}`} />
}

export function StatCard({ label, value, unit, caption, variant }) {
  return (
    <Card variant={variant}>
      <dl className="stat">
        <dt>{label}</dt>
        <dd>{value == null ? 'Unavailable' : <>{value}{unit && <small> {unit}</small>}</>}</dd>
      </dl>
      {caption && <p className="caption">{caption}</p>}
    </Card>
  )
}

export function Badge({ variant = 'success', children }) {
  return <small className={`badge tone-${variant}`}>{children ?? variant}</small>
}

export function Input({ label, id, error, hint, ...props }) {
  const generatedId = useId()
  const fieldId = id || generatedId
  const description = [
    props['aria-describedby'], hint && fieldId + '-hint', error && fieldId + '-error',
  ].filter(Boolean).join(' ')

  return (
    <div className="field">
      <label htmlFor={fieldId}>{label}</label>
      {hint && <span className="caption" id={fieldId + '-hint'}>{hint}</span>}
      <input {...props} id={fieldId} aria-invalid={error ? true : props['aria-invalid']}
        aria-describedby={description || undefined} />
      {error && <span id={fieldId + '-error'} className="validation">{error}</span>}
    </div>
  )
}
