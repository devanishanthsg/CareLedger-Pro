import { Container } from '../../components/common/Container'
import { Button, Card } from '../../components/ui/Controls'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { workspaces } from '../../routes/routeConfig'

export default function LoginPage() {
  const { select } = useDemoWorkspace()
  return (
    <Container className="page" narrow>
      <b className="eyebrow">Role preview</b>
      <h1>Choose a demo workspace</h1>
      <p>Explore the prototype without signing in. Your choice changes navigation only and clears on refresh. It grants no access to real data.</p>
      <div className="choices">
        {workspaces.map(choice => (
          <Card key={choice.label}>
            <h2>{choice.label}</h2>
            <p>{choice.role === 'admin' ? 'Platform-wide preview' : 'Single simulated site'}</p>
            <Button variant={choice.role === 'admin' ? 'primary' : 'outline'}
              onClick={() => select(choice)}>Preview {choice.label}</Button>
          </Card>
        ))}
      </div>
    </Container>
  )
}
