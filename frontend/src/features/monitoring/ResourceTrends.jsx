import Visualization from '../../components/visualization/Visualization'
import SampleLine from '../../components/visualization/SampleLine'
import Bars from '../../components/visualization/Bars'
import { diskComparison, footprintPolicy } from './diskGrowth'
import { workspaces } from '../../routes/routeConfig'
import { scopesFor } from '../analytics/measures'
import { comparison } from './resourceSeries'
import '../../styles/resource-trends.css'

function Trend({ data, ceiling }) {
  const { panel, rows, unit, sampleCount, latest, peak, mean } = data
  const memory = unit === 'MiB'
  const basis = memory ? panel.memoryBasis + ' memory' :
    panel.cpuBasis === 'capacity' ? 'Capacity-normalized CPU' : 'Summed-core CPU'
  const description = [
    panel.level + ' · ' + basis, panel.definition, panel.scope,
    panel.cadenceMs ? 'Expected interval ' + panel.cadenceMs + ' ms' : 'No fixed cadence supplied. Points only.',
    panel.protocol, panel.workload, panel.configuration, panel.environment,
    memory && '1 MiB = 1,048,576 bytes. Decimal MB uses 1,000,000 bytes.',
    panel.comparisonDesign,
  ].filter(Boolean).join(' · ')
  return <Visualization title={panel.metric + ' · ' + panel.experiment} state="available"
    description={description} source={panel.source} provenance={{ experiment: panel.experiment, study: panel.study }}
    rows={rows} unit={unit} rowHeading="Elapsed time (ms)" series={[{ label: basis }]}
    summary={<>
      <dl className="sample-summary">
        <div><dt>Latest observed at {latest.elapsedMs} ms</dt><dd>{latest.values[0]} {unit}</dd></div>
        <div><dt>Observed peak</dt><dd>{peak} {unit}</dd></div>
        <div><dt>Valid samples</dt><dd>{sampleCount} in {panel.durationMs} ms</dd></div>
        {panel.mean && <div><dt>Supplied {panel.mean.method.toLowerCase()}</dt>
          <dd>{mean} {unit} {panel.mean.weighting}</dd></div>}
      </dl>
      <p>Rings mark the peak calculated from supplied samples. Sampling can miss higher values.</p>
    </>}
    renderPlot={props => <SampleLine {...props} coordinate="elapsedMs" cadence={panel.cadenceMs ?? null}
      domain={[0, panel.durationMs]} ceiling={ceiling} label={value => value + ' ms'} />} />
}

function DiskGrowth({ group }) {
  const { runs, maximum, message } = diskComparison(group)
  if (message) return <Visualization title="Disk storage growth" message={message} />
  return runs.map(run => {
    const { panel, rows } = run
    const policy = footprintPolicy(run)
    return <Visualization key={panel.experiment} title={'Disk storage growth · ' + panel.category}
      state="available" unit="bytes" source={panel.source} rowHeading="Elapsed interval"
      description={[panel.basis + ' size', panel.definition, panel.scope, 'Baseline ' + panel.baseline,
        'Left shows decreases and right shows increases. Only recorded intervals are shown.'].join(' · ')}
      provenance={{ experiment: panel.experiment, study: panel.study }} rows={rows}
      summary={policy && <p>Last recorded end size · {rows.at(-1).values[1]} bytes · {policy}.</p>}
      series={[{ label: 'Signed change' }, { label: 'End size · table only' }]}
      renderPlot={props => <Bars {...props} signed maximum={maximum} />} />
  })
}

const metrics = ['CPU utilization', 'Memory consumption', 'Disk storage growth']

export default function ResourceTrends({ workspace, view, panels }) {
  const historical = Boolean(view)
  const title = historical ? 'Historical research measurements' : 'Operational resource trends'
  const allowed = workspaces.includes(workspace) && (historical
    ? view.category === 'Resource efficiency' && scopesFor(workspace).includes(view.scope)
    : workspace === workspaces[0])
  if (allowed && Array.isArray(panels) && panels.length > 8) {
    return <Visualization title={title} message="Select at most eight panels." />
  }
  const visible = allowed && Array.isArray(panels) && panels.length > 0 &&
    Array.from(panels).every(p => p?.authorized === true &&
      metrics.includes(p.metric) &&
      (historical ? p.mode === 'research' && p.scope === view.scope && p.study === view.study &&
        p.distribution === view.distribution && (workspace.role === 'admin' || p.releaseApproved === true)
        : p.mode === 'operational' && p.scope === 'Overall'))
  if (!visible) return <Visualization title={title} message="Trends require a history of verified measurements." />
  return <section className="resource-trends">
    <h2>{title}</h2>
    {metrics.map(metric => {
      const group = panels.filter(p => p.metric === metric)
      if (!group.length) return null
      if (metric === 'Disk storage growth') return <DiskGrowth key={metric} group={group} />
      const { series, ceiling, message } = comparison(group)
      return message ? <Visualization key={metric} title={metric} message={message} /> :
        series.map(item => <Trend key={metric + item.panel.experiment} data={item} ceiling={ceiling} />)
    })}
  </section>
}
