import Visualization, { DataTable, markers, VisualizationFeedback } from '../../components/visualization/Visualization'
import { Card } from '../../components/ui/Controls'
import { isRecord } from '../../utils/measurements'
import { compareExperiments, measures, validateMatrix, validateMeasurement, validateProvenance } from './measures'
import '../../styles/evaluation.css'

// Map the selected analytics rows to Task 03's internal comparison convention.
function arm(record, metric) {
  const { metadata: meta, values, method, experiment, lineage, protocol, trainingData,
    subsetOf, partitionRecipe, round } = record
  const raw = values?.[metric]
  const measurement = isRecord(raw) ? { metric, ...raw } : raw
  return {
    method, experiment, lineage, protocol, trainingData, subsetOf, partitionRecipe, round, measurement,
    task: meta['Prediction task'], dataset: meta['Dataset version'], population: meta['Evaluation split identifier'],
    configuration: meta['Training configuration'], partition: meta['Partition strategy'],
    model: meta['Model version'], seed: meta['Random seed'],
  }
}

function scoreRow(label, records) {
  const runs = records.map(record => arm(record, label))
  const scores = runs.map(run => validateMeasurement(run.measurement))
  const withheld = reason => ({ label, reason, values: records.map(() => null) })
  for (const [i, score] of scores.entries()) {
    const m = runs[i].measurement
    if (score.status === 'invalid') return withheld('Invalid measurement. ' + score.explanation)
    if (score.status === 'valid' && (m.metric !== label ||
        (m.average === 'binary' && m.positiveClass !== records[i].metadata['Positive class definition']))) {
      return withheld('Metric or positive class conflicts with its label.')
    }
  }
  if (scores.some(score => score.status !== 'valid')) {
    return {
      label, values: scores.map(score => score.status === 'undefined' ? 'undefined' : null),
      reason: scores.some(score => score.status === 'valid') ? 'Insufficient evidence across methods.' : null,
    }
  }
  const check = runs.length > 1
    ? compareExperiments(runs, { variable: 'method', seedMode: 'matched' })
    : validateProvenance(runs[0])
  if (check.status === 'incompatible') return withheld('Incompatible experiments. ' + check.explanation)
  if (check.status === 'insufficient-evidence') return withheld('Insufficient evidence. ' + check.explanation)
  return {
    label, values: scores.map(score => score.value), bounds: scores.map(score => score.bounds),
    intervals: scores.map(({ bounds: b }) => b &&
      b.lower + '–' + b.upper + ' · ' + b.method + (b.level == null ? '' : ' · level ' + b.level)),
  }
}

const ticks = [0, 0.25, 0.5, 0.75, 1]
const position = number => number * 100 + '%'

export function ScoreTrack({ value, bounds, symbol }) {
  return <svg width="100%" height="22" focusable="false">
    <line x2="100%" y1="11" y2="11" stroke="var(--sage)" />
    {ticks.map(tick => <line key={tick} x1={position(tick)} x2={position(tick)}
      y1="2" y2="20" stroke="var(--sage)" />)}
    {bounds && <line x1={position(bounds.lower)} x2={position(bounds.upper)}
      y1="11" y2="11" stroke="currentColor" strokeWidth="4" />}
    <g transform="translate(-8 3)">
      <svg x={position(value)} width="16" height="16">
        <path d={markers[symbol]} fill="currentColor" stroke="white" />
      </svg>
    </g>
  </svg>
}

export function DotPlot({ rows, series }) {
  return rows.filter(row => row.bounds).map(row => <div className="score-group" key={row.label}>
    <strong>{row.label}</strong>
    <div className="score-axis">{ticks.map(tick => <span key={tick}>{tick}</span>)}</div>
    {series.map(({ label, symbol }, i) => <div className={'score-track ' + symbol} key={label}>
      <div>{label} <span>{row.values[i]}</span></div>
      <ScoreTrack value={row.values[i]} bounds={row.bounds[i]} symbol={symbol} />
    </div>)}
  </div>)
}

export function ConfusionMatrix({ matrix, method }) {
  if (matrix?.labels?.length > 500 || matrix?.counts?.length > 500) {
    return <VisualizationFeedback message="Select at most 500 observations per matrix series." />
  }
  const check = validateMatrix(matrix)
  const heading = axis => axis === 'actual' ? 'Actual' : 'Predicted'
  return <Card as="section" className="viz">
    <h2>Confusion matrix · {method}</h2>
    {check.status === 'valid' ? <DataTable unit="count"
      caption={'Evaluation samples · ' + check.total} rowHeading={heading(matrix.axes[0]) + ' class'}
      series={matrix.labels.map(label => ({ label: heading(matrix.axes[1]) + ' · ' + label }))}
      rows={matrix.labels.map((label, i) => ({ label, values: matrix.counts[i] }))} />
      : <VisualizationFeedback message={matrix == null ? 'Class counts unavailable.' : check.explanation} />}
  </Card>
}

// Caller must first restrict the evidence to one authorized view.
export default function Evaluation({ records, hospital }) {
  const rows = measures['Model performance'].map(([label]) => scoreRow(label, records))
  const series = records.map(({ method }, i) => ({ label: method, symbol: Object.keys(markers)[i] }))
  const comparable = rows.some(row => row.bounds)
  return <>
    <Visualization title="Model performance" state="available" unit="fraction" rowHeading="Metric"
      description="Scores run from 0 to 1. Lines show supplied intervals. Only matched methods share a plot. AUC values summarize discrimination without showing a curve."
      source={records[0].metadata['Dataset version']} series={series} rows={rows} renderPlot={DotPlot} />
    {rows.some(row => row.reason) && <Card as="section">
      <h2>Withheld scores</h2>
      {rows.filter(row => row.reason).map(row => <p key={row.label}>{row.label} · {row.reason}</p>)}
    </Card>}
    {records.length === 1 || comparable
      ? records.map(record => <ConfusionMatrix key={record.method} method={record.method}
          matrix={!hospital || record.countsApproved === true ? record.matrix : null} />)
      : <VisualizationFeedback message="Matrix comparison requires compatible evaluation evidence." />}
  </>
}
