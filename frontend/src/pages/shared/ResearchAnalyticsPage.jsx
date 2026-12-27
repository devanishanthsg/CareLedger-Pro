import { useState } from 'react'
import { Button } from '../../components/ui/Controls'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { predictionTasks } from '../../features/prediction/tasks'
import { distributions, measures, scopesFor } from '../../features/analytics/measures'
import Results from '../../features/analytics/Results'
import '../../styles/analytics.css'

function Choice({ label, options, value, change }) {
  return <label className="field">{label}
    <select value={value} onChange={event => change(event.target.value)}>
      {options.map(option => <option key={option} value={option}>{option}</option>)}
    </select>
  </label>
}

export default function ResearchAnalyticsPage() {
  const { workspace, study: task, chooseStudy } = useDemoWorkspace()
  const scopes = scopesFor(workspace)
  const studies = predictionTasks.map(task => task.title)
  const study = task.title
  const [distribution, setDistribution] = useState(distributions[0])
  const [category, setCategory] = useState(Object.keys(measures)[0])
  const [selected, setSelected] = useState(scopes[0])
  const scope = scopes.includes(selected) ? selected : scopes[0]
  const view = { study, distribution, category, scope }

  return <div className="analytics">
    <span className="eyebrow">{workspace.label} · Research preview</span>
    <h1>Research analytics</h1>
    <p>Explore the planned evaluation. Choosing settings does not run an experiment.</p>
    <section className="experiment">
      <h2>Experiment settings</h2>
      <div className="experiment-controls">
        <Choice label="Prediction study" options={studies} value={study}
          change={title => chooseStudy(predictionTasks.find(item => item.title === title)?.id)} />
        <Choice label="Data distribution" options={distributions} value={distribution} change={setDistribution} />
        <Choice label="Evaluation scope" options={scopes} value={scope} change={setSelected} />
      </div>
      <p role="status">{study} · {distribution} · {scope}</p>
    </section>
    <div className="analytics-actions">
      <div role="group" aria-label="Analysis category">
        {Object.keys(measures).map(name => <Button variant="ghost" key={name}
          aria-pressed={name === category} onClick={() => setCategory(name)}>{name}</Button>)}
      </div>
      <Button disabled title="Requires verified exportable results">Export results</Button>
    </div>
    <Results key={JSON.stringify([workspace.label, view])} view={view} workspace={workspace} />
  </div>
}
