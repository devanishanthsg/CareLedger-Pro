import { useId } from 'react'
import { Card } from '../ui/Controls'
import { EmptyState, ErrorState, LoadingState } from '../feedback/States'
import '../../styles/visualization.css'

const text = value => typeof value === 'string' ? value.trim() : ''
const metadata = {
  study: 'Research study', experiment: 'Experiment ID', model: 'Model version',
  seed: 'Random seed', dataset: 'Dataset version', partition: 'Partitioning',
  timestamp: 'Measurement timestamp',
}

export function MeasurementDetails({ provenance }) {
  const fields = Object.entries(metadata).filter(([key]) =>
    text(provenance?.[key]) || Number.isFinite(provenance?.[key]))
  if (!fields.length) return null
  return <details className="viz-details">
    <summary>Measurement details</summary>
    <dl>{fields.map(([key, label]) =>
      <div key={key}><dt>{label}</dt><dd>{provenance[key]}</dd></div>)}</dl>
  </details>
}

export const markers = {
  circle: 'M8 1a7 7 0 1 0 0 14A7 7 0 1 0 8 1',
  square: 'M1 1h14v14H1z',
  triangle: 'M8 0L16 15H0z',
  diamond: 'M8 0l8 8-8 8-8-8z',
}

export function Legend({ series }) {
  return <ul className="viz-legend" aria-label="Series">
    {series.map(({ label, symbol }, index) => {
      const shape = Object.hasOwn(markers, symbol) ? symbol : Object.keys(markers)[index % 4]
      return <li key={label}>
        <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16">
          <path fill="currentColor" d={markers[shape]} />
        </svg>
        <span>{label}</span>
      </li>
    })}
  </ul>
}

function reading(value) {
  if (value === 'undefined') return 'Undefined'
  return Number.isFinite(value) ? String(value) : 'Unavailable'
}

// Each row holds one label and values in the same order as the series.
export function DataTable({ caption, unit, series, rows, rowHeading = 'Observation' }) {
  const id = useId()
  return <div className="viz-scroll" role="region" tabIndex={0} aria-labelledby={id}>
    <table>
      <caption id={id}>{caption} ({unit})</caption>
      <thead><tr><th scope="col">{rowHeading}</th>
        {series.map(item => <th scope="col" key={item.label}>{item.label} ({unit})</th>)}
      </tr></thead>
      <tbody>{rows.map((row, index) => <tr key={index}>
        <th scope="row">{text(row?.label) || 'Observation ' + (index + 1)}</th>
        {series.map((item, column) => <td key={item.label}>
          {reading(row?.values?.[column])}
          {row?.intervals?.[column] && <small className="score-range">{row.intervals[column]}</small>}
        </td>)}
      </tr>)}</tbody>
    </table>
  </div>
}

export function VisualizationFeedback({ state, message, onRetry }) {
  if (state === 'loading') return <LoadingState message="Loading measurements…" />
  if (state === 'error') return <ErrorState message="Measurements could not be displayed." onRetry={onRetry} />
  if (state === 'empty') return <EmptyState message="No observations in this dataset." />
  if (state === 'disconnected') return <EmptyState message="Measurement source disconnected." />
  return <EmptyState message={text(message) || 'Measurements unavailable.'} />
}

export default function Visualization({
  title, description, unit, source, provenance, state = 'unavailable', message, onRetry,
  series, rows, caption, rowHeading, renderPlot, summary: details,
}) {
  const id = useId()
  const heading = text(title) || 'Measurements'
  const summary = text(description)
  let status = state
  if (state === 'available') {
    if (!Array.isArray(rows)) status = 'unavailable'
    else if (!rows.length) status = 'empty'
    else if (rows.length > 500 || series?.length > 4) {
      status = 'unavailable'
      message = 'Select at most 500 observations per series and four comparable runs.'
    }
    else if (!text(unit) || !Array.isArray(series) || !series.length ||
      !series.every(item => text(item?.label)) ||
      new Set(series.map(item => item.label)).size !== series.length) status = 'error'
  }

  return <Card as="section" className="viz" aria-labelledby={id}
    aria-describedby={summary ? id + '-description' : undefined}>
    <h2 id={id}>{heading}</h2>
    {summary && <p id={id + '-description'}>{summary}</p>}
    {status === 'available' ? <>
      <p>Unit · {unit} · Source · {text(source) || 'Unavailable'}</p>
      {details}
      {renderPlot && <div className="viz-plot" aria-hidden="true">{renderPlot({ rows, series, unit })}</div>}
      <Legend series={series} />
      <DataTable caption={text(caption) || heading} {...{ unit, series, rows, rowHeading }} />
      <MeasurementDetails provenance={provenance} />
    </> : <VisualizationFeedback state={status} message={message} onRetry={onRetry} />}
  </Card>
}
