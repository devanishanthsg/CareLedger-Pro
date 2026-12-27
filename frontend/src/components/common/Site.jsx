import { Badge } from '../ui/Controls'
import { Container } from './Container'

export function Header({ label = 'Research prototype' }) {
  return (
    <header>
      <Container className="bar">
        <strong><span aria-hidden="true">✚</span> CareLedger-Pro</strong>
        <Badge>{label}</Badge>
      </Container>
    </header>
  )
}

export function SimulationBanner({ children = 'Simulated data' }) {
  return <div className="simulation" role="status"><strong>Simulation Mode</strong> — {children}</div>
}

export function ResearchDisclaimer({ children }) {
  return <><strong>Research only.</strong> Clinical validity has not been established. Do not use for patient care. {children}</>
}

export function Footer({ children }) {
  return <Container as="footer"><ResearchDisclaimer />{children}</Container>
}
