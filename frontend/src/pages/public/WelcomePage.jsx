import { useEffect, useRef } from 'react'
import HospitalNetwork from '../../assets/HospitalNetwork'
import { Launch } from './LandingNavigation'

const topics = [
  ['Diabetes prediction', 'How well could models trained across sites identify patterns associated with diabetes?', 'M40 8C34 20 18 33 18 47a22 22 0 0 0 44 0C62 33 46 20 40 8ZM27 47q0 10 10 12'],
  ['Heart disease prediction', 'Would a model trained together generalize better across hospitals than one trained at a single site?', 'M40 68 13 41C-5 20 24 2 40 22 56 2 85 20 67 41ZM9 39h20l6-10 9 21 6-11h21'],
  ['30-day readmission', 'Could a shared model help researchers study the chance of a return to hospital within 30 days?', 'M12 17h56v48H12ZM12 30h56M26 10v13M54 10v13M48 52a10 10 0 1 0-16 2m0-8v9h-9'],
]

const questions = [
  ['Can I use this for patient care?', 'No. CareLedger-Pro is an educational research prototype. It does not generate clinical predictions or provide medical advice.'],
  ['Which hospitals are involved?', 'Hospital A, Hospital B and Hospital C are simulated workspaces. They represent no real healthcare providers.'],
  ['What happens to my data?', 'Do not enter patient information. Your demo workspace choice stays in memory and clears on refresh. Choosing a workspace does not authenticate you.'],
  ['Does federated learning guarantee privacy?', 'No. Even when records stay local, model updates can reveal information. Further safeguards and evaluation would be needed.'],
  ['What would the blockchain verify?', 'A recorded hash could help detect changes to a model file. It cannot establish that training was correct or that the model is clinically accurate.'],
]

function Network() {
  const frame = useRef(null)
  useEffect(() => {
    if (!window.IntersectionObserver) return
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('in-view')
        observer.disconnect()
      }
    })
    observer.observe(frame.current)
    return () => observer.disconnect()
  }, [])
  return <div className="cl-network" ref={frame}><HospitalNetwork /></div>
}

export default function WelcomePage() {
  return <>
    <section className="cl-wrap cl-hero">
      <div>
        <span className="cl-label">Healthcare research platform</span>
        <h1>Better healthcare research. <em>Built together.</em></h1>
        <p>Explore how three simulated hospitals could train shared prediction models while keeping patient records at each site.</p>
        <div className="cl-actions"><Launch /><a href="#research">Explore Research <span aria-hidden="true">↓</span></a></div>
      </div>
      <div className="cl-art" aria-hidden="true"><span>Fig. 01 &nbsp; / &nbsp; Connected research</span></div>
    </section>

    <section className="cl-wrap cl-section" id="research">
      <span className="cl-label">Planned studies</span>
      <h2>Research questions</h2>
      <div className="cl-cards">
        {topics.map(([title, text, path]) => <article key={title}>
          <svg viewBox="0 0 80 80" aria-hidden="true"><path d={path}/></svg>
          <h3>{title}</h3><p>{text}</p>
          <a href="#methodology">View methodology<span className="sr"> for {title}</span> ↘</a>
        </article>)}
      </div>
    </section>

    <section className="cl-wrap cl-section cl-pair" id="collaboration">
      <Network />
      <div>
        <span className="cl-label">How it works</span>
        <h2>Three hospitals, one shared model</h2>
        <h3>Federated learning</h3>
        <p>In the proposed study, hospitals A, B and C would train locally and exchange model updates. A coordinator would aggregate those updates into a global model for the next round. Updates can still carry privacy risks.</p>
        <h3>Blockchain auditing</h3>
        <p>A planned ledger would record model hashes so researchers could trace updates and check file integrity. A matching hash cannot prove correct training or clinical accuracy.</p>
      </div>
    </section>

    <section className="cl-wrap cl-section" id="methodology">
      <span className="cl-label">Research methodology</span>
      <h2>Three ways to train</h2>
      <p>We plan to compare each approach on the same prediction tasks. Experiments and results are pending.</p>
      <ol className="cl-cards">
        <li><h3>Local</h3><p>Train a separate model using each simulated hospital’s records.</p></li>
        <li><h3>Centralized</h3><p>Pool the study data to train one comparison model.</p></li>
        <li><h3>Federated</h3><p>Combine local updates and evaluate the shared model across sites.</p></li>
      </ol>
    </section>

    <section className="cl-wrap cl-section cl-pair" id="faq">
      <h2>Frequently asked questions</h2>
      <div>{questions.map(([q, a]) => <details key={q}><summary>{q}</summary><p>{a}</p></details>)}</div>
    </section>
    <section className="cl-wrap cl-end"><h2>Explore the simulation</h2><Launch /></section>
  </>
}
