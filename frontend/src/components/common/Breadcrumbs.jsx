import { Link } from 'react-router-dom'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { overview } from '../../routes/routeConfig'

export default function Breadcrumbs({ route, scope }) {
  const { workspace } = useDemoWorkspace()
  return (
    <nav className="crumbs" aria-label="Breadcrumb">
      <Link to="/">Home</Link>
      {!route.overview && (
        <>
          <span aria-hidden="true">/</span>
          <Link to={overview(workspace)}>{scope} overview</Link>
        </>
      )}
      <span aria-hidden="true">/</span>
      <span aria-current="page">{route.title}</span>
    </nav>
  )
}
