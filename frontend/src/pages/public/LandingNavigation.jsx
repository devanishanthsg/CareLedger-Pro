import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { ResearchDisclaimer } from '../../components/common/Site'

const sections = { research: 'Research', collaboration: 'How it works', methodology: 'Methodology', faq: 'FAQ' }

function Brand() {
  return <a className="cl-brand" href="#top">
    <svg width="36" height="36" viewBox="0 0 36 36" aria-hidden="true">
      {[0,90,180,270].map(angle => <path key={angle} transform={'rotate(' + angle + ' 18 18)'}
        fill={angle % 180 ? '#0D9488' : '#102E2B'} d="M13 1h5q5 0 5 5v6l-5 5-5-5Z"/>)}
    </svg>CareLedger<span>Pro</span>
  </a>
}

export function Launch() {
  return <Link className="cl-launch" to="/login">Launch Workspace <span aria-hidden="true">↗</span></Link>
}

function Links({ close }) {
  return Object.entries(sections).map(([id, label]) =>
    <a key={id} href={'#' + id} onClick={close}>{label}</a>)
}

export function LandingHeader() {
  const [open, setOpen] = useState(false)
  const toggle = useRef(null)
  return <header id="top" onKeyDown={event => {
    if (open && event.key === 'Escape') {
      setOpen(false)
      toggle.current.focus()
    }
  }}>
    <div className="cl-wrap cl-bar">
      <Brand />
      <button ref={toggle} aria-expanded={open} aria-controls="cl-menu" onClick={() => setOpen(!open)}>
        {open ? 'Close' : 'Menu'} <span aria-hidden="true">{open ? '×' : '☰'}</span>
      </button>
      <nav id="cl-menu" aria-label="Main" className={open ? 'is-open' : ''}>
        <Links close={() => setOpen(false)} />
        <Launch />
      </nav>
    </div>
  </header>
}

export function LandingFooter() {
  return <footer className="cl-wrap">
    <Brand />
    <nav aria-label="Footer"><Links /></nav>
    <ResearchDisclaimer />
  </footer>
}
