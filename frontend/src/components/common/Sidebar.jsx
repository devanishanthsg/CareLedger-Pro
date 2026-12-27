import { NavLink } from 'react-router-dom'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { routes, canPreview } from '../../routes/routeConfig'
import { Button } from '../ui/Controls'

import WorkspaceIcon from './WorkspaceIcon'

export default function Sidebar({ scope, close }) {
  const { workspace } = useDemoWorkspace()
  return (
    <>
      {close && <Button size="small" onClick={close}>Close menu</Button>}
      <p className="rail-label">{scope} · {close ? workspace.label + ' · Simulation Mode · Research only' : 'Demo'}</p>
      <nav aria-label={workspace.label + ' demo'}>
        {routes.filter(route => canPreview(route, workspace)).map(route => {
          const name = route.nav || route.title
          return (
            <NavLink key={route.path} end to={route.path} title={name} aria-label={name} onClick={close}>
              <WorkspaceIcon name={route.overview ? 'overview' : route.path} />
              <span>{name}</span>
            </NavLink>
          )
        })}
      </nav>
    </>
  )
}
