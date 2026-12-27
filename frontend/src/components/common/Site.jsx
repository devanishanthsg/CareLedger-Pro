import { Badge } from '../ui/Controls'
import { Container } from './Container'

export function Header({ label = 'Research prototype', children }) {
  return (
    <header>
      <Container className="bar">
        <strong><span className="brand-mark" aria-hidden="true">✚</span> CareLedger-Pro</strong>
        <Badge variant="success">{label}</Badge>
        {children}
      </Container>
    </header>
  )
}

export function SimulationBanner({ children = 'Simulated data' }) {
  return <div className="simulation" role="status"><strong>Simulation Mode</strong> — {children}</div>
}

export function ResearchDisclaimer({ children }) {
  return <p className="disclaimer"><strong>Research only.</strong> Clinical validity has not been established. Do not use for patient care. {children}</p>
}

export function Footer({ children }) {
  return <Container as="footer" className="site-footer"><ResearchDisclaimer />{children}</Container>
}
