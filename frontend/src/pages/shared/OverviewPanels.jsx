import { Link } from 'react-router-dom'
import { Card, Badge } from '../../components/ui/Controls'
import WorkspaceIcon from '../../components/common/WorkspaceIcon'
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
        <h2>Prediction studies</h2>
        <ul className="task-list">
          {tasks.map(task => <li key={task}>{task}<Badge variant="info">Planned</Badge></li>)}
        </ul>
      </Card>
      <Card as="section">
        <h2>Research availability</h2>
        <dl className="availability">
          <div><dt>{hospital ? 'Local training' : 'Training rounds'}</dt><dd>Not connected</dd></div>
          <div><dt>{hospital ? 'Site models' : 'Global model'}</dt><dd>Unavailable</dd></div>
          {!hospital && <div><dt>Blockchain</dt><dd>Not connected</dd></div>}
        </dl>
      </Card>
      <Card as="section" className="shortcuts">
        <h2>Workspace shortcuts</h2>
        <div>{shortcuts.map(route => (
          <Link key={route.path} to={route.path}><WorkspaceIcon name={route.path} />{route.title} <span aria-hidden="true">↗</span></Link>
        ))}</div>
      </Card>
    </div>
  )
}
