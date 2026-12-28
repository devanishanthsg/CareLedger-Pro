import { Link } from 'react-router-dom'
import { Container } from '../../components/common/Container'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { overview } from '../../routes/routeConfig'

export default function ErrorPage({ route }) {
  const { workspace } = useDemoWorkspace()
  return (
    <Container className="page" narrow>
      <h1>{route.title}</h1>
      <p>{route.path === '/403'
        ? 'This page is unavailable in the current demo workspace.'
        : 'We couldn’t find this page. Check the address or return home.'}</p>
      <div className="actions">
        <Link className="button" to="/">Return home</Link>
        <Link to={workspace ? overview(workspace) : '/login'}>
          {workspace ? 'Workspace overview' : 'Choose a demo workspace'}
        </Link>
      </div>
    </Container>
  )
}
