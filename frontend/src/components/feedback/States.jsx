import { Button } from '../ui/Controls'

export function LoadingState({ message = 'Loading…' }) {
  return <div className="state" role="status">{message}</div>
}

export function EmptyState({ message = 'No items to display.', children }) {
  return <div className="state" role="status">{message}{children}</div>
}

export function ErrorState({ message = 'Unable to load this content.', onRetry }) {
  return (
    <div className="state">
      <div role="alert">{message}</div>
      {onRetry && <Button onClick={onRetry}>Try again</Button>}
    </div>
  )
}
