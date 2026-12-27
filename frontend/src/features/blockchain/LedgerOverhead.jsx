import Visualization from '../../components/visualization/Visualization'
import { workspaces } from '../../routes/routeConfig'
import { scopesFor } from '../analytics/measures'
import { ScoreTrack } from '../analytics/Evaluation'
import { overheadRows, proofComparison } from './overhead'
import '../../styles/ledger-overhead.css'

const titles = {
  proof: 'Merkle proof verification duration',
  latency: 'Transaction confirmation latency', audit: 'Audit verification duration',
  hash: 'Model hash verification duration', storage: 'Blockchain storage growth',
}

function TimingPoints({ rows, maximum }) {
  const max = maximum ?? rows.reduce((peak, r) => Math.max(peak, r.values[0] ?? 0), 0)
  return <div className="ledger-points">
    {rows.map(({ label, values: [value] }) => <div className="score-track" key={label}>
      <div><span>{label}</span><strong>{Number.isFinite(value) ? value + ' ms' :
        value === 'undefined' ? 'Undefined' : 'Unavailable'}</strong></div>
      {Number.isFinite(value) && <ScoreTrack value={max ? value / max : 0} symbol="circle" />}
    </div>)}
    {max > 0 && <div className="ledger-axis"><span>0 ms</span><span>{max} ms</span></div>}
  </div>
}

function StorageSteps({ rows }) {
  const start = rows[0].height
  const end = rows.at(-1).height
  const peak = rows.reduce((max, row) => Math.max(max, row.values[0] ?? 0), 0)
  const x = r => start === end ? 200 : (r.height - start) / (end - start) * 400
  const y = r => 150 - r.values[0] / (peak || 1) * 150
  return <div className="ledger-steps">
    {peak > 0 && <span>{peak} bytes</span>}
    <svg viewBox="0 0 400 150" focusable="false">
      {[0, 75, 150].map(tick => <line key={tick} x2="400" y1={tick} y2={tick} stroke="var(--sage)" />)}
      {rows.map((r, index) => {
        const prev = rows[index - 1]
        return r.values[0] !== null && <g key={r.height}>
          {prev && prev.values[0] !== null && prev.height + 1 === r.height &&
            <path d={'M' + x(prev) + ' ' + y(prev) + 'H' + x(r) + 'V' + y(r)}
              fill="none" stroke="var(--teal)" strokeWidth="3" />}
          <circle cx={x(r)} cy={y(r)} r="5" fill="var(--forest)" />
        </g>
      })}
    </svg>
    <span>0 bytes</span>
    <div className="ledger-axis"><span>Height {start}</span>{start !== end && <span>Height {end}</span>}</div>
  </div>
}

function MeasurementPanel({ panel, maximum }) {
  const { message, rows, description } = overheadRows(panel)
  const title = titles[panel.kind]
  if (message) return <Visualization title={title} message={message} />
  const storage = panel.kind === 'storage'
  const context = [description, panel.operation, panel.definition, panel.interval, panel.windowMs + ' ms window',
    'Sample count ' + panel.sampleCount, panel.validators, panel.workload, panel.configuration].join(' · ')
  return <Visualization title={title} description={context} source={panel.source} state="available"
    provenance={{ experiment: panel.experiment, study: panel.study }} rows={rows}
    unit={storage ? 'bytes' : 'ms'} rowHeading={storage ? 'Block height' : 'Observation'}
    series={storage ? [{ label: 'Absolute storage' }, { label: 'Signed change · table only' }] : [{ label: 'Elapsed time' }]}
    renderPlot={storage ? StorageSteps : props => <TimingPoints {...props} maximum={maximum} />} />
}

// Explorer is administrator-only. Hospital research views accept summary percentiles only.
export default function LedgerOverhead({ workspace, view, panels }) {
  const admin = workspace === workspaces[0]
  const permitted = workspaces.includes(workspace) && (view
    ? view.category === 'Audit overhead' && scopesFor(workspace).includes(view.scope) : admin)
  if (permitted && Array.isArray(panels) && panels.length > 8) {
    return <Visualization title="Blockchain overhead" message="Select at most eight panels." />
  }
  const visible = permitted && Array.isArray(panels) ? panels.filter(panel =>
    panel?.authorized === true && Object.hasOwn(titles, panel.kind) &&
    (view ? panel.study === view.study && panel.distribution === view.distribution && panel.scope === view.scope
      : scopesFor(workspace).includes(panel.scope)) &&
    (admin || (panel.kind === 'latency' && panel.summaryApproved === true && panel.points?.length === 0))) : []
  const proofs = visible.filter(p => p.kind === 'proof')
  if (visible.some(panel => visible.filter(other => other.kind === panel.kind).length > 4)) {
    return <Visualization title="Blockchain overhead" message="Select at most four runs per metric." />
  }
  const comparison = proofComparison(proofs)
  return <div className="ledger-overhead">
    {comparison.message && <Visualization title={titles.proof} message={comparison.message} />}
    {visible.length ? visible.map((panel, index) => panel.kind === 'proof' && comparison.message ? null :
      <MeasurementPanel key={index} panel={panel} maximum={panel.kind === 'proof' ? comparison.maximum : undefined} />) :
      <Visualization title="Blockchain overhead" message="No authorized measurements available. Submission or application acceptance alone does not prove finality." />}
  </div>
}
