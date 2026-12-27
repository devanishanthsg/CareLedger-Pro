import { NavLink } from 'react-router-dom'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { routes, canPreview } from '../../routes/routeConfig'
import { Button } from '../ui/Controls'

export default function Navigation({ demo = false }) {
  const { workspace, exit } = useDemoWorkspace()
  const links = routes.filter(route => demo ? canPreview(route, workspace) : route.access === 'public')
  return (
    <nav className={demo ? 'navigation workspace-nav' : 'navigation'} aria-label={demo ? workspace.label + ' demo' : 'Public'}>
      {links.map(route => (
        <NavLink key={route.path} end to={route.path}>{route.nav || route.title}</NavLink>
      ))}
      {!demo && workspace && <Button variant="outline" size="small" onClick={exit}>Exit demo</Button>}
    </nav>
  )
}
