import { Link } from 'react-router-dom'
import { Card, Badge } from '../../components/ui/Controls'
import { EmptyState } from '../../components/feedback/States'
import { routes, canPreview } from '../../routes/routeConfig'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'

export const tasks = ['Diabetes prediction', 'Heart disease prediction', '30-day hospital readmission prediction']

export default function OverviewPanels() {
  const { workspace } = useDemoWorkspace()
  const hospital = workspace.role === 'hospital'
  const shortcuts = routes.filter(route => canPreview(route, workspace) && !route.overview)
  return (
    <div className="panels">
      <Card as="section">
        <h2>Prediction tasks</h2>
        <ul className="task-list">
          {tasks.map(task => <li key={task}>{task}<Badge variant="info">Planned</Badge></li>)}
        </ul>
      </Card>
      <Card as="section">
        <h2>{hospital ? 'Local training' : 'Training overview'}</h2>
        <EmptyState message={hospital ? 'No local training rounds are connected.' : 'No training rounds are connected.'} />
        <p>Model versions are unavailable.</p>
        {!hospital && <p>Blockchain auditing is not connected.</p>}
      </Card>
      <Card as="section" className="shortcuts">
        <h2>Workspace shortcuts</h2>
        <div>{shortcuts.map(route => (
          <Link key={route.path} to={route.path}>{route.title} <span aria-hidden="true">→</span></Link>
        ))}</div>
      </Card>
    </div>
  )
}
