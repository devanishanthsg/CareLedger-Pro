import { Badge, StatCard } from '../../components/ui/Controls'
import { ErrorState, LoadingState } from '../../components/feedback/States'

export function Measurement({ label, unit, value }) {
  const valid = Number.isFinite(value) && value >= 0 && (unit !== '%' || value <= 100)
  return <StatCard label={label} value={valid ? value : null} unit={unit} />
}

const tones = new Map([
  ['Available', 'success'], ['Degraded', 'warning'], ['Unavailable', 'error'],
  ['Unknown', 'neutral'], ['Not connected', 'neutral'],
])

export function Service({ name, status = 'Not connected' }) {
  const health = tones.has(status) ? status : 'Unknown'
  return <div><dt>{name}</dt><dd><Badge variant={tones.get(health)}>{health}</Badge></dd></div>
}

// Presentation props only. Freshness must come from an approved source.
export function Provenance({ source, verifiedAt, freshness, state = 'disconnected' }) {
  if (state === 'loading') return <LoadingState message="Checking telemetry…" />
  if (state === 'error') return <ErrorState message="Telemetry availability is unknown." />
  const connected = state === 'available'
  const time = connected && verifiedAt instanceof Date && Number.isFinite(verifiedAt.getTime())
  return <details className="monitor-origin" open>
    <summary>Measurement details</summary>
    <dl>
      <div><dt>Source</dt><dd>{connected && source || 'Not connected'}</dd></div>
      <div><dt>Last verified update</dt><dd>{time
        ? <time dateTime={verifiedAt.toISOString()}>{verifiedAt.toUTCString()}</time>
        : 'Unavailable'}</dd></div>
      <div><dt>Freshness</dt><dd>{connected && freshness || 'Unknown'}</dd></div>
      <div><dt>Availability</dt><dd>{connected ? 'Available' : 'Unavailable'}</dd></div>
    </dl>
  </details>
}
