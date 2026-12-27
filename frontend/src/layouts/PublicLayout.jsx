import { useEffect, useRef } from 'react'
import { useLocation } from 'react-router-dom'
import { Header, Footer, SimulationBanner } from '../components/common/Site'
import { Container } from '../components/common/Container'
import Navigation from '../components/common/Navigation'
import { useDemoWorkspace } from '../context/DemoWorkspaceContext'

export default function PublicLayout({ children, simulated = false }) {
  const { workspace } = useDemoWorkspace()
  const { pathname } = useLocation()
  const main = useRef(null)

  useEffect(() => {
    window.scrollTo(0, 0)
    const heading = main.current.querySelector('h1')
    if (heading) {
      heading.tabIndex = -1
      heading.focus({ preventScroll: true })
    }
  }, [pathname])

  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <Header><Navigation /></Header>
      {(workspace || simulated) && (
        <SimulationBanner>{workspace?.label || 'Demo'} · Research only · No authenticated session</SimulationBanner>
      )}
      {workspace && <Container><Navigation demo /></Container>}
      <main id="main" ref={main} tabIndex={-1}>{children}</main>
      <Footer />
    </>
  )
}
