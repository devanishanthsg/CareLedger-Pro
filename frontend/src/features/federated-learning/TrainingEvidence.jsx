import Visualization, { VisualizationFeedback } from '../../components/visualization/Visualization'
import { Card } from '../../components/ui/Controls'
import { workspaces } from '../../routes/routeConfig'
import { named } from '../../utils/measurements'
import { DotPlot } from '../analytics/Evaluation'
import { historyRows, partitionRows, participation, resourceRows, sites, weightRows } from './evidence'
import RoundLine from '../../components/visualization/SampleLine'
import Bars from '../../components/visualization/Bars'
import '../../styles/training-evidence.css'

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
  if (global && (runs?.length > 500 || evidence?.pair?.length > 2)) {
    return <VisualizationFeedback message="Select at most 500 checkpoints and one pair of partition runs." />
  }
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
  if (resources?.length > (admin && weights ? 6 : 7)) {
    return <VisualizationFeedback message="Select at most eight panels including participation and any weights." />
  }
  const panels = Array.isArray(resources) ? resources.filter(panel =>
    panel?.scope === evidence.scope && panel.experiment === evidence.experiment &&
    (admin || ['Local training', 'Model download', 'Update upload'].includes(panel.kind))) : []
  if (rounds?.length > 500 || panels.some(panel => panel.points?.length > 500)) {
    return <VisualizationFeedback message="Select at most 500 observations per series." />
  }
  if (panels.some(panel => panels.filter(other => other.kind === panel.kind).length > 4)) {
    return <VisualizationFeedback message="Select at most four runs per metric." />
  }
  if (Array.isArray(rounds) && rounds.some(row => row?.scope != null && row.scope !== evidence.scope ||
      row?.experiment != null && row.experiment !== evidence.experiment)) {
    return <VisualizationFeedback message="Round scope or experiment differs from this selection." />
  }
  return <div className="training-evidence">
    <ParticipationGrid rounds={rounds} columns={admin ? sites : [workspace.label]} />
    {admin && weights && <AggregationWeights set={weights} rounds={rounds} />}
    {panels.map((panel, i) => <ResourceChart key={i} panel={panel} />)}
  </div>
}
