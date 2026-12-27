import WorkspaceIcon from '../../components/common/WorkspaceIcon'
import { Container } from '../../components/common/Container'
import { Button, Card } from '../../components/ui/Controls'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { workspaces } from '../../routes/routeConfig'

export default function LoginPage() {
  const { select } = useDemoWorkspace()
  return (
    <Container className="page">
      <b className="eyebrow">Simulation Mode</b>
      <h1>Choose a demo workspace</h1>
      <p>Preview the research platform as an administrator or a simulated hospital. No sign-in or real data access. Refreshing clears your choice.</p>
      <div className="choices">
        {workspaces.map(choice => (
          <Card key={choice.label}>
            <span className="choice-symbol" aria-hidden="true">
              <WorkspaceIcon name={choice.role === 'admin' ? 'overview' : '/admin/hospitals'} />
            </span>
            <h2>{choice.label}</h2>
            <p>{choice.role === 'admin' ? 'Explore the study across all three hospitals.' : 'Explore prediction tasks and local training for this site.'}</p>
            <Button variant={choice.role === 'admin' ? 'primary' : 'outline'}
              onClick={() => select(choice)}>Preview {choice.label} <span aria-hidden="true">↗</span></Button>
          </Card>
        ))}
      </div>
    </Container>
  )
}
