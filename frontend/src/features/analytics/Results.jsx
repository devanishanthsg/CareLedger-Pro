import { Card } from '../../components/ui/Controls'
import { AnalyticsEvidence } from '../federated-learning/TrainingEvidence'
import { EmptyState, ErrorState, LoadingState } from '../../components/feedback/States'
import { displayEvidence, formatMeasure, measures, methodsFor, provenance, scopesFor } from './measures'
import { workspaces } from '../../routes/routeConfig'
import Evaluation from './Evaluation'
import LedgerOverhead from '../blockchain/LedgerOverhead'
import ResourceTrends from '../monitoring/ResourceTrends'
import { validateMeasurement } from '../../utils/measurements'

// Legacy rows cannot establish a CPU basis or support cross-run resource comparisons.
function legacyReading(view, rows, row, name) {
  const reading = row.values?.[name]
  if (view.category === 'Audit overhead') return name === 'Transaction throughput' ? reading : null
  if (name === 'CPU utilization') return null
  if (name === 'Peak memory usage') {
    if (rows.length !== 1 || !reading || reading.metric && reading.metric !== 'Memory consumption') return null
    return validateMeasurement({ ...reading, metric: 'Memory consumption' }).status === 'valid' ? reading : null
  }
  return reading
}

export function Metric({ reading, unit }) {
  return <span className="measurement">{formatMeasure(reading, unit)}</span>
}

function PlannedScores({ scope }) {
  const methods = methodsFor(scope)
  return <div className="analytics-scroll" role="region" aria-label="Performance comparison" tabIndex={0}>
    <table>
      <caption>Model performance · All scores use a 0–1 scale</caption>
      <thead><tr><th scope="col">Metric</th>{methods.map(method =>
        <th key={method} scope="col">{method}</th>)}</tr></thead>
      <tbody>{measures['Model performance'].map(([name, unit]) =>
        <tr key={name}><th scope="row">{name}</th>
          {methods.map(method => <td key={method}>
            <Metric unit={unit} />
          </td>)}
        </tr>)}</tbody>
    </table>
  </div>
}

function Provenance({ view, rows }) {
  const selection = {
    'Prediction task': view.study, 'Partition strategy': view.distribution, 'Evaluation scope': view.scope,
  }
  return <Card as="section" className="provenance">
    <h2>Experiment provenance</h2>
    {!rows.length && <p>Only planned settings are shown. No run has been verified.</p>}
    {(rows.length ? rows : [{ metadata: selection }]).map(row =>
      <div key={row.method ?? 'planned'}>
        {row.method && <h3>{row.method}</h3>}
        <dl>{provenance.map(key => <div key={key}>
          <dt>{key}</dt><dd>{row.metadata[key] ?? 'Unavailable'}</dd>
        </div>)}</dl>
      </div>)}
  </Card>
}

export default function Results({ view, workspace, state = 'disconnected', records, evidence, onRetry }) {
  const permitted = workspaces.includes(workspace) && scopesFor(workspace).includes(view.scope)
  if (state === 'available' && permitted && Array.isArray(records) && records.length > 4) {
    return <EmptyState message="Select at most four runs per metric." />
  }
  const valid = state === 'available' && permitted && displayEvidence(view, records)
  const rows = valid || []
  if (view.category === 'Resource efficiency' && state === 'available' && Array.isArray(evidence?.resources)) {
    return <ResourceTrends workspace={workspace} view={view} panels={evidence.resources} />
  }
  if (view.category === 'Audit overhead' && state === 'available' && Array.isArray(evidence?.overhead)) {
    return <LedgerOverhead workspace={workspace} view={view} panels={evidence.overhead} />
  }
  let feedback = <EmptyState message="Results unavailable. The experiment service is disconnected." />
  if (state === 'loading') feedback = <LoadingState message="Loading research evidence…" />
  if (state === 'empty') feedback = <EmptyState message="No approved aggregates." />
  if (state === 'error') feedback = <ErrorState message="Results could not be loaded." onRetry={onRetry} />
  if (state === 'available') feedback = valid ? null :
    <EmptyState message="Comparison withheld. Evidence must match the selected study, scope, population, partition, seed and metric definitions." />

  return <div className="analytics-results">
    {view.category === 'Model performance' && valid ? <Evaluation records={rows} hospital={workspace.role === 'hospital'} /> : <Card as="section">
      <h2>{view.category}</h2>
      {feedback}
      {view.category === 'Model performance' ? <>
        <p>Plots require validated scores from comparable runs. Confusion matrices require labeled class counts.</p>
        <PlannedScores scope={view.scope} />
      </> : <>
        <p>{view.category === 'Audit overhead'
          ? 'Confirmation latency measures time from submission to finality. Submission alone does not establish finality.'
          : 'These measures describe training experiments. Frontend build and installation costs are excluded.'}</p>
        {(rows.length ? rows : [{}]).map(row => <div key={row.method ?? 'planned'}>
          {row.method && <h3>{row.method}</h3>}
          <dl className="measure-list">{measures[view.category].map(([name, unit]) =>
            <div key={name}><dt>{name} ({unit})</dt><dd><Metric unit={unit}
              reading={legacyReading(view, rows, row, name)} /></dd></div>)}</dl>
        </div>)}
      </>}
    </Card>}
    {view.category === 'Model performance' && <AnalyticsEvidence workspace={workspace} view={view}
      evidence={state === 'available' ? evidence : null} />}
    {view.category === 'Audit overhead' && state === 'disconnected' &&
      <LedgerOverhead workspace={workspace} view={view} />}
    {view.category === 'Resource efficiency' && state === 'disconnected' &&
      <ResourceTrends workspace={workspace} view={view} />}
    <Provenance view={view} rows={rows} />
  </div>
}
