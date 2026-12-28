import { Link } from 'react-router-dom'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { Button } from '../ui/Controls'

export default function DashboardTopbar({ compact, toggle, open, desktopToggle }) {
  const { workspace, exit } = useDemoWorkspace()
  return (
    <header className="topbar">
      <Button ref={desktopToggle} variant="ghost" className="rail-toggle" aria-controls="desktop-menu"
        aria-expanded={!compact} aria-label={compact ? 'Expand sidebar' : 'Collapse sidebar'} onClick={toggle}>
        <span aria-hidden="true">{compact ? '»' : '«'}</span>
      </Button>
      <Button variant="ghost" className="menu-toggle" aria-haspopup="dialog" onClick={open}>☰ Menu</Button>
      <Link className="brand" to="/"><span className="brand-mark" aria-hidden="true">✚</span>CareLedger-Pro</Link>
      <Link className="identity" to="/login" title="Change demo workspace">{workspace.label}</Link>
      <Button variant="outline" size="small" onClick={exit}>Exit demo</Button>
    </header>
  )
}
