import { Card, Badge } from '../../components/ui/Controls'
import { EmptyState, LoadingState, ErrorState } from '../../components/feedback/States'

export function ModelAvailability({ task }) {
  return <section className="model-info" aria-live="polite" aria-atomic="true">
    <div>
      <h2>{task.title}</h2>
      <p>{task.guidance}</p>
    </div>
    <Badge variant="neutral">Model unavailable</Badge>
  </section>
}

export function PredictionResult({ state = 'empty', verifiedContent }) {
  return <Card as="section">
    <h2>Prediction result</h2>
    {state === 'loading' ? <LoadingState message="Loading result…" />
      : state === 'error' ? <ErrorState message="Result unavailable. Select another study." />
      : state === 'verified' && verifiedContent ? <div role="status">{verifiedContent}</div>
      : <EmptyState message="Prediction unavailable. No result has been generated." />}
  </Card>
}
