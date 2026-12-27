import Visualization, { VisualizationFeedback } from '../../components/visualization/Visualization'
import { Card } from '../../components/ui/Controls'
import { workspaces } from '../../routes/routeConfig'
import { named } from '../../utils/measurements'
import { DotPlot } from '../analytics/Evaluation'
import { historyRows, partitionRows, participation, resourceRows, sites, weightRows } from './evidence'
import '../../styles/training-evidence.css'

function RoundLine({ rows, unit }) {
  const start = rows[0].round
  const end = rows.at(-1).round
  const values = rows.map(r => r.values[0]).filter(Number.isFinite)
  const low = values.reduce((a, b) => Math.min(a, b), 0)
  const high = unit === 'fraction' ? 1 : values.reduce((a, b) => Math.max(a, b), 0) || 1
  const x = r => start === end ? 200 : 400 * ((r.round - start) / (end - start))
  const scale = Math.max(high, -low)
  const y = r => 150 * ((high / scale - r.values[0] / scale) / (high / scale - low / scale))
  const valid = r => Number.isFinite(r?.values[0])
  return <div className="round-chart">
    <div>{high} {unit}</div>
    <svg viewBox="0 0 400 150" focusable="false">
      {[0, 75, 150].map(y => <line key={y} x2="400" y1={y} y2={y} stroke="var(--sage)" />)}
      {rows.map((row, i) => {
        const prev = rows[i - 1]
        return valid(row) && <g key={row.round}>
          {valid(prev) && prev.round + 1 === row.round &&
            <line x1={x(prev)} x2={x(row)} y1={y(prev)} y2={y(row)} stroke="var(--teal)" strokeWidth="3" />}
          <circle cx={x(row)} cy={y(row)} r="5" fill="var(--forest)" />
        </g>
      })}
    </svg>
    <div>{low} {unit}</div>
    <div className="round-axis">{start === end ? <span>Round {start}</span> :
      <><span>Round {start}</span><span>Round {end}</span></>}</div>
  </div>
}

function Bars({ rows, unit }) {
  const max = unit === 'fraction' ? 1 : rows.reduce((n, r) => Math.max(n, Number.isFinite(r.values[0]) ? r.values[0] : 0), 0)
  return <div className="training-bars">
    {rows.map(({ label, values: [value] }) => <div key={label}>
      <span>{label} · {Number.isFinite(value) ? value + ' ' + unit : value === 'undefined' ? 'Undefined' : 'Unavailable'}</span>
      {Number.isFinite(value) && <svg height="12" focusable="false">
        <rect width="100%" height="12" rx="4" fill="var(--sage)" />
        <rect width={(max ? value / max * 100 : 0) + '%'} height="12" rx="4" fill="var(--forest)" />
      </svg>}
    </div>)}
    <div className="round-axis"><span>0</span><span>{max} {unit}</span></div>
  </div>
}

function details(run) {
  return { study: run.task, experiment: run.experiment, dataset: run.dataset, seed: run.seed, partition: run.partition }
}

export function TrainingConvergence({ runs }) {
  const { rows, unit, metric, calculation, message } = historyRows(runs)
  return <Visualization title="Training convergence" state={rows ? 'available' : 'unavailable'}
    message={message} rows={rows} unit={unit} rowHeading="Training round"
    source={runs?.[0]?.dataset} provenance={rows && details(runs[0])}
    description={rows && metric + ' · ' + calculation + '. Gaps indicate missing evidence. Stopping does not establish convergence.'}
    series={[{ label: 'Global model · ' + metric }]} renderPlot={RoundLine} />
}

function PartitionComparison({ runs }) {
  const { rows, message } = partitionRows(runs)
  if (!rows) return <Visualization title="IID versus Non-IID" message={message} />
  return <Visualization title="IID versus Non-IID" state="available" unit="fraction" rows={rows}
    description={'Round ' + runs[0].round + ' · Matched seed ' + runs[0].seed + ' · Full scale 0–1'}
    rowHeading="Metric" source={runs[0].dataset} renderPlot={DotPlot}
    series={runs.map((r, i) => ({ label: r.partition, symbol: i ? 'square' : 'circle' }))} />
}

// Scope both views to the selected study before comparing partitions.
export function AnalyticsEvidence({ workspace, view, evidence }) {
  const global = workspaces.includes(workspace) &&
    view.scope === (workspace.role === 'admin' ? 'Overall' : 'Authorized global')
  const matches = runs => global && Array.isArray(runs) && runs.every(r => r?.scope === view.scope && r.task === view.study)
  const runs = evidence?.history
  return <>
    <TrainingConvergence runs={matches(runs) && runs.every(r => r.partition === view.distribution) ? runs : null} />
    {workspace === workspaces[0] && view.scope === 'Overall' && matches(evidence?.pair) &&
      <PartitionComparison runs={evidence.pair} />}
  </>
}

function ParticipationGrid({ rounds, columns }) {
  const grid = participation(rounds, columns)
  return <Card as="section" className="viz">
    <h2>Hospital participation</h2>
    <p>Participation or submission alone does not establish acceptance for aggregation.</p>
    {grid.length ? <div className="viz-scroll" tabIndex={0} role="region" aria-label="Hospital participation">
      <table><caption>Recorded status by training round</caption>
        <thead><tr><th scope="col">Round</th>{columns.map(c => <th key={c} scope="col">{c}</th>)}</tr></thead>
        <tbody>{grid.map(({ round, cells }) => <tr key={round}><th scope="row">{round}</th>
          {cells.map((cell, i) => <td key={columns[i]}>{cell}</td>)}</tr>)}</tbody>
      </table>
    </div> : <VisualizationFeedback message="Participation unavailable. Missing evidence does not indicate rejection." />}
  </Card>
}

function AggregationWeights({ set, rounds }) {
  const rows = weightRows(set, rounds)
  if (!rows) return <Visualization title="FedAvg weights" message="Verified, authorized contributions unavailable." />
  return <Visualization title="FedAvg weights" state="available" rows={rows} unit="fraction" rowHeading="Hospital"
    description={(set.complete ? 'Complete' : 'Partial') + ' · Round ' + set.round + '. Applied coefficients do not indicate ownership or importance.'}
    source="Accepted updates" series={[{ label: 'Applied share' }]} renderPlot={Bars} />
}

function ResourceChart({ panel }) {
  const data = resourceRows(panel)
  if (!data) return <VisualizationFeedback message="Inconsistent or incomplete resource measurements." />
  return <Visualization {...data} title={panel.kind} state="available" source={panel.source}
    rowHeading="Period" series={[{ label: panel.kind }]} renderPlot={Bars} />
}

export default function TrainingEvidence({ workspace, evidence }) {
  const admin = workspace === workspaces[0]
  if (!workspaces.includes(workspace) || !named(evidence?.experiment) ||
      evidence.scope !== (admin ? 'Overall' : workspace.label)) {
    return <Visualization title="Training measurements"
      message="Participation, communication and timing require verified round records." />
  }
  const { rounds, weights, resources } = evidence
  return <div className="training-evidence">
    <ParticipationGrid rounds={rounds} columns={admin ? sites : [workspace.label]} />
    {admin && weights && <AggregationWeights set={weights} rounds={rounds} />}
    {Array.isArray(resources) && resources.map((panel, i) =>
      panel?.scope === evidence.scope && panel.experiment === evidence.experiment &&
      (admin || ['Local training', 'Model download', 'Update upload'].includes(panel.kind)) &&
      <ResourceChart key={i} panel={panel} />)}
  </div>
}
