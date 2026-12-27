import { useEffect, useRef, useState } from 'react'
import { Container } from '../components/common/Container'
import { SimulationBanner, ResearchDisclaimer } from '../components/common/Site'
import Sidebar from '../components/common/Sidebar'
import DashboardTopbar from '../components/common/DashboardTopbar'
import Breadcrumbs from '../components/common/Breadcrumbs'
import { useDemoWorkspace } from '../context/DemoWorkspaceContext'

// Keep keyboard traversal inside the dialog, including at browser chrome boundaries.
function wrapTab(event) {
  if (event.key !== 'Tab') return
  const controls = event.currentTarget.querySelectorAll('button, a[href]')
  const first = controls[0]
  const last = controls[controls.length - 1]
  if (event.target === (event.shiftKey ? first : last)) {
    event.preventDefault()
    const destination = event.shiftKey ? last : first
    destination.focus()
  }
}

export default function DashboardLayout({ children, route, scope }) {
  const { workspace } = useDemoWorkspace()
  const [compact, setCompact] = useState(false)
  const drawer = useRef(null)
  const desktopToggle = useRef(null)

  useEffect(() => {
    const dialog = drawer.current
    const desktop = window.matchMedia('(min-width: 64rem)')
    function close() {
      if (!desktop.matches || !dialog.open) return
      dialog.close()
      // The drawer trigger is now hidden, so focus its desktop counterpart.
      desktopToggle.current?.focus()
    }
    desktop.addEventListener('change', close)
    return () => desktop.removeEventListener('change', close)
  }, [])

  useEffect(() => { drawer.current.close() }, [route])

  return (
    <div className={compact ? 'dashboard compact' : 'dashboard'}>
      <a href="#main" className="skip">Skip to content</a>
      <DashboardTopbar desktopToggle={desktopToggle} compact={compact} toggle={() => setCompact(value => !value)}
        open={() => drawer.current.showModal()} />
      <SimulationBanner>{workspace.label} · Research only · No authenticated session</SimulationBanner>
      <aside className="rail" id="desktop-menu"><Sidebar scope={scope} /></aside>
      <dialog id="workspace-menu" ref={drawer} onKeyDown={wrapTab} className="drawer" aria-label="Workspace navigation">
        <Sidebar scope={scope} close={() => drawer.current.close()} />
      </dialog>
      <div className="canvas">
        <Container>
          <Breadcrumbs route={route} scope={scope} />
          <main id="main" tabIndex={-1}>{children}</main>
          <footer className="site-footer"><ResearchDisclaimer /></footer>
        </Container>
      </div>
    </div>
  )
}
