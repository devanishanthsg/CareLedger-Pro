import { Header, Footer, SimulationBanner } from '../components/common/Site'
import { Container } from '../components/common/Container'
import Navigation from '../components/common/Navigation'
import { useDemoWorkspace } from '../context/DemoWorkspaceContext'

export default function PublicLayout({ children, simulated = false }) {
  const { workspace } = useDemoWorkspace()
  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <Header><Navigation /></Header>
      {(workspace || simulated) && (
        <SimulationBanner>{workspace?.label || 'Demo'} · Research only · No authenticated session</SimulationBanner>
      )}
      {workspace && <Container><Navigation demo /></Container>}
      <main id="main" tabIndex={-1}>{children}</main>
      <Footer />
    </>
  )
}
