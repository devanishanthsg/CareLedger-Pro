import { Button, Card } from '../../components/ui/Controls'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import ResourceTrends from '../../features/monitoring/ResourceTrends'
import { EmptyState } from '../../components/feedback/States'
import { Measurement, Provenance, Service } from '../../features/monitoring/Telemetry'
import '../../styles/monitoring.css'

const resources = [
  ['CPU utilization', '%'], ['Memory utilization', '%'], ['Memory consumption', 'MB'],
  ['Disk utilization', '%'], ['Project storage consumption', 'GB'], ['API response time', 'ms'],
]
const timings = [
  ['API latency', 'ms'], ['Training execution time', 's'],
  ['Blockchain confirmation latency', 'ms'], ['Verification processing time', 'ms'],
]
const services = [
  'FastAPI backend', 'MySQL database', 'Federated learning engine',
  'CometBFT network', 'Model integrity verification service',
]
const policy = [
  ['Target project footprint', '3 GB'], ['Hard working limit', '4 GB'],
  ['Free-space safety buffer', '1 GB'], ['Frontend allocation', '700 MB'],
  ['Execution environment', 'Local CPU'], ['Development budget', '₹0'],
]

function Metrics({ title, items }) {
  return <section aria-label={title}>
    <h2>{title}</h2>
    <div className="monitor-grid">{items.map(([label, unit]) =>
      <Measurement key={label} label={label} unit={unit} />)}</div>
  </section>
}

export default function SystemMonitoringPage({ panels } = {}) {
  const workspace = useDemoWorkspace()?.workspace
  return <div className="monitor">
    <span className="eyebrow">Administrator · Operations</span>
    <h1>System monitoring</h1>
    <section className="monitor-banner" aria-label="Telemetry status">
      <div className="monitor-intro">
        <svg width="44" height="44" viewBox="0 0 44 44" aria-hidden="true">
          <circle cx="22" cy="22" r="22" fill="var(--sage)" />
          <path d="M9 22h7l4-10 5 20 4-10h6" fill="none" stroke="var(--forest)" strokeWidth="2" strokeLinejoin="round" />
        </svg>
        <div>
          <h2>Telemetry disconnected</h2>
          <p id="refresh-note">Measurements and refresh are unavailable until a monitoring source is connected.</p>
        </div>
        <Button disabled aria-describedby="refresh-note">Refresh</Button>
      </div>
      <Provenance />
    </section>
    <Metrics title="Resource utilization" items={resources} />
    <div className="monitor-pair">
      <Card as="section">
        <h2>Service health</h2>
        <p>Missing telemetry does not indicate a service outage.</p>
        <dl className="monitor-list">{services.map(name => <Service key={name} name={name} />)}</dl>
      </Card>
      <Card as="section" className="monitor-policy">
        <h2>Project resource policy</h2>
        <p>Planning limits only. Actual usage and device capacity are unknown.</p>
        <dl className="monitor-list">{policy.map(([name, value]) =>
          <div key={name}><dt>{name}</dt><dd>{value}</dd></div>)}</dl>
      </Card>
    </div>
    <Metrics title="Operational performance" items={timings} />
    <ResourceTrends workspace={workspace} panels={panels} />
    <div className="monitor-pair">
      <Card as="section"><h2>Recent system events</h2>
        <EmptyState message="Event history is unavailable while disconnected." />
      </Card>
    </div>
  </div>
}
