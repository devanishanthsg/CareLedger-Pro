import { Button } from '../ui/Controls'

export function LoadingState({ message = 'Loading…' }) {
  return (
    <div className="state tone-info" role="status">
      <span className="spinner" aria-hidden="true" />{message}
    </div>
  )
}

export function EmptyState({ message = 'No items to display.', children }) {
  return (
    <div className="state tone-neutral">
      <div role="status">{message}</div>
      {children}
    </div>
  )
}

export function ErrorState({ message = 'Unable to load this content.', onRetry }) {
  return (
    <div className="state tone-error">
      <div role="alert"><strong>Error</strong> — {message}</div>
      {onRetry && <Button variant="outline" size="small" onClick={onRetry}>Try again</Button>}
    </div>
  )
}
