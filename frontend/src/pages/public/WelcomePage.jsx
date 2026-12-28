import { Link } from 'react-router-dom'
import HospitalNetwork from '../../assets/HospitalNetwork'
import { Container } from '../../components/common/Container'
import { Button, Card } from '../../components/ui/Controls'

const topics = [
  ['Healthcare prediction', 'Study diabetes, heart disease and 30-day hospital readmission risk.', 'The project will examine each prediction task separately. This prototype produces no patient risk scores.', 'M2 12h5l3-8 4 16 3-8h5'],
  ['Federated learning', 'Explore how hospitals can train a shared model while keeping records local.', 'Each simulated hospital would train locally and share model updates for aggregation.', 'M12 8v5m0 0-6 4m6-4 6 4M9 2h6v6H9zM2 16h6v6H2zm14 0h6v6h-6z'],
  ['Blockchain auditing', 'Trace how model updates could be recorded and checked across sites.', 'The proposed ledger would reference model updates so researchers could review their history without publishing patient records.', 'M12 2 3 6v6q0 6 9 10 9-4 9-10V6zM8 12l3 3 5-6'],
]

export default function WelcomePage() {
  return (
    <>
      <section className="hero">
        <Container className="intro">
          <div>
            <b className="eyebrow">Healthcare research platform</b>
            <h1>CareLedger<span>-Pro</span></h1>
            <p>Explore how three simulated hospitals could build prediction models together while keeping patient records at each site.</p>
            <div className="actions">
              <Button size="large" href="#research">Explore research <span aria-hidden="true">↓</span></Button>
              <Link to="/login">Choose a demo workspace</Link>
            </div>
          </div>
          <HospitalNetwork />
        </Container>
      </section>
      <Container as="section" className="research" id="research">
        <h2>Research areas</h2>
        <div className="cards">
          {topics.map(([title, description, detail, icon]) => (
            <Card as="article" key={title}>
              <svg className="topic-icon" aria-hidden="true" viewBox="0 0 24 24"><path d={icon}/></svg>
              <h3>{title}</h3>
              <p>{description}</p>
              <details>
                <summary>Learn more<span className="sr"> about {title}</span></summary>
                <p>{detail}</p>
              </details>
            </Card>
          ))}
        </div>
      </Container>
    </>
  )
}
