import { useRef, useState } from 'react'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { Badge, Button, Card, Input } from '../../components/ui/Controls'
import { EmptyState } from '../../components/feedback/States'
import { predictionTasks } from '../../features/prediction/tasks'
import { inventoryScopes, matchingStudies } from '../../features/models/registry'
import { IntegrityPanel, ModelMetadata, VersionHistory } from '../../features/models/RegistryPanels'
import '../../styles/models.css'

function Inventory({ workspace, study }) {
  const admin = workspace.role === 'admin'
  const scopes = inventoryScopes(workspace)
  const [scope, setScope] = useState(scopes[0])
  return <>
    <section className="inventory" aria-live="polite">
      <div>
        <h2>{study.title}</h2>
        <p>{study.guidance}</p>
      </div>
      <Badge variant="neutral">Registry disconnected</Badge>
    </section>
    <div className="registry-grid">
      <Card as="section">
        <h2>Model metadata</h2>
        {admin ? <p>{scope} · Inventory unavailable</p> :
          <fieldset className="scope-options">
            <legend>Model inventory · Unavailable</legend>
            {scopes.map(name => <label key={name}>
              <input type="radio" name="scope" checked={name === scope} onChange={() => setScope(name)} />
              {name}
            </label>)}
          </fieldset>}
        <ModelMetadata study={study.title} scope={scope} />
      </Card>
      <div>
        <VersionHistory key={scope} admin={admin} />
        <IntegrityPanel />
      </div>
    </div>
  </>
}

export default function ModelRegistryPage() {
  const { workspace } = useDemoWorkspace()
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('all')
  const [selection, setSelection] = useState(predictionTasks[0].id)
  const search = useRef(null)
  const studies = matchingStudies(query, category)
  const current = studies.find(task => task.id === selection) ?? studies[0]

  function clear() {
    setCategory('all')
    setQuery('')
    search.current.focus()
  }

  return <div className="registry">
    <span className="eyebrow">{workspace.label} · Research preview</span>
    <h1>Model registry</h1>
    <p>Explore planned studies. Trained artifacts and version records are unavailable until the registry is connected.</p>
    <div className="registry-filters">
      <Input ref={search} label="Search studies" type="search" placeholder="Search by study name"
        value={query} onChange={event => setQuery(event.target.value)} />
      <label className="field">Study category
        <select value={category} onChange={event => setCategory(event.target.value)}>
          <option value="all">All studies</option>
          {predictionTasks.map(task => <option key={task.id} value={task.id}>{task.title}</option>)}
        </select>
      </label>
      <Button variant="outline" onClick={clear}>Clear filters</Button>
    </div>
    {current ? <>
      <fieldset>
        <legend>Planned studies</legend>
        <div className="study-options">
          {studies.map(task => <label key={task.id}>
            <input type="radio" name="registry-study" value={task.id} checked={task === current}
              onChange={() => setSelection(task.id)} />
            <svg viewBox="0 0 80 80" aria-hidden="true"><path d={task.path} /></svg>
            <strong>{task.title}</strong>
          </label>)}
        </div>
      </fieldset>
      <Inventory key={workspace.label + current.id} workspace={workspace} study={current} />
    </> : <EmptyState message="No planned studies match. Clear filters to see all studies." />}
  </div>
}
