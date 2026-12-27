import { useLocation } from 'react-router-dom'
import { LandingHeader, LandingFooter } from '../pages/public/LandingNavigation'
import { Header, Footer, SimulationBanner } from '../components/common/Site'
import { Container } from '../components/common/Container'
import Navigation from '../components/common/Navigation'
import { useDemoWorkspace } from '../context/DemoWorkspaceContext'

export default function PublicLayout({ children, simulated = false }) {
  const { workspace } = useDemoWorkspace()
  const { pathname } = useLocation()
  const home = pathname === '/'
  return (
    <div className={home ? 'landing' : pathname === '/login' ? 'selector' : undefined}>
      <a className="skip" href="#main">Skip to content</a>
      {home ? <LandingHeader /> : <Header><Navigation /></Header>}
      {(workspace || simulated) && (
        <SimulationBanner>{workspace?.label || 'Demo'} · Research only · No authenticated session</SimulationBanner>
      )}
      {workspace && <Container><Navigation demo /></Container>}
      <main id="main" tabIndex={-1}>{children}</main>
      {home ? <LandingFooter /> : <Footer />}
    </div>
  )
}
