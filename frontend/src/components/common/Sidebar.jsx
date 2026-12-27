import { NavLink } from 'react-router-dom'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { routes, canPreview } from '../../routes/routeConfig'
import { Button } from '../ui/Controls'

const icons = {
  'Overview': 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  'Hospital management': 'M4 21V3h16v18z M9 10h6m-3-3v6 M10 21v-4h4v4',
  'Healthcare prediction': 'M2 12h5l3-8 4 16 3-8h5',
  'Federated learning': 'M9 2h6v6H9z M2 16h6v6H2z M16 16h6v6h-6z M12 8v4l-7 4m7-4 7 4',
  'Model registry': 'M2 7l10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5',
  'Research analytics': 'M4 20V9m8 11V4m8 16v-7',
  'Blockchain explorer': 'M12 2 3 6v6q0 6 9 10 9-4 9-10V6z M8 12l3 3 5-6',
  'System monitoring': 'M2 3h20v14H2z M12 17v4m-5 0h10 M5 10h4l2-4 3 8 2-4h3',
  'Audit logs': 'M5 3h14v18H5z M9 8h6m-6 4h6m-6 4h4',
}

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
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d={icons[name]} /></svg>
              <span>{name}</span>
            </NavLink>
          )
        })}
      </nav>
    </>
  )
}
