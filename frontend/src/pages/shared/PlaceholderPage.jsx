import { Container } from '../../components/common/Container'
import { EmptyState } from '../../components/feedback/States'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'

export default function PlaceholderPage({ route }) {
  const { workspace } = useDemoWorkspace()
  const hospital = workspace.role === 'hospital'
  return (
    <Container className="page">
      <b className="eyebrow">{workspace.label} · {hospital ? 'Single site' : 'Platform'} preview</b>
      <h1>{route.title}</h1>
      <p>{hospital && route.hospital ? route.hospital : route.description}</p>
      <EmptyState message="Planned feature. This preview has no live functionality or data." />
    </Container>
  )
}
