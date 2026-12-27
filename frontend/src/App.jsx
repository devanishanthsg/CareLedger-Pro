const topics = [
  ['Healthcare prediction', 'Study diabetes, heart disease and 30-day hospital readmission risk.', 'The project will examine each prediction task separately. This prototype produces no patient risk scores.', 'M2 12h5l3-8 4 16 3-8h5'],
  ['Federated learning', 'Explore how hospitals can train a shared model while keeping records local.', 'Each simulated hospital would train locally and share model updates for aggregation.', 'M12 8v5m0 0-6 4m6-4 6 4M9 2h6v6H9zM2 16h6v6H2zm14 0h6v6h-6z'],
  ['Blockchain auditing', 'Trace how model updates could be recorded and checked across sites.', 'The proposed ledger would reference model updates so researchers could review their history without publishing patient records.', 'M12 2 3 6v6q0 6 9 10 9-4 9-10V6zM8 12l3 3 5-6'],
]

function Network() {
  return (
    <svg className="network" viewBox="0 0 500 330" role="img" aria-label="Concept diagram of three simulated hospitals linked to a shared model">
      <defs>
        <linearGradient id="blue" x2="1" y2="1">
          <stop stopColor="#60a5fa"/><stop offset="1" stopColor="#1d4ed8"/>
        </linearGradient>
        <g id="hospital">
          <path fill="#bfdbfe" d="M-64 0 0-32 64 0v9L0 41-64 9Z"/>
          <path fill="white" stroke="#93c5fd" d="M-64 0 0-32 64 0 0 32Z"/>
          <path fill="#93c5fd" d="M-37 0v-60L0-78l37 18V0L0 18Z"/>
          <path fill="#eff6ff" d="M-37 0v-60L0-42v60Z"/>
          <path fill="white" stroke="#bfdbfe" d="M-37-60 0-78l37 18L0-42Z"/>
          <path fill="#2563eb" transform="translate(-18 -30) skewY(26)" d="M-4-12h8v8h8v8H4v8h-8V4h-8v-8h8Z"/>
          <path stroke="#2563eb" strokeWidth="5" transform="skewY(-26)" d="M8-31h21M8-19h21M8-7h21"/>
        </g>
      </defs>
      <g fill="none" stroke="#93c5fd">
        {[80,145,210].map(r => <ellipse key={r} cx="250" cy="180" rx={r} ry={r/2} opacity=".65"/>)}
        <path stroke="#0d9488" strokeWidth="3" strokeDasharray="6 5" d="M250 78V184L87 262M250 184l163 78"/>
      </g>
      <use href="#hospital" x="250" y="82"/>
      <use href="#hospital" x="87" y="262"/>
      <use href="#hospital" x="413" y="262"/>
      {[24,12,0].map(y => <g key={y} transform={'translate(250 '+(164+y)+')'}>
        <path fill="#1e40af" d="M-55 0 0-27 55 0v8L0 35-55 8Z"/>
        <path fill="url(#blue)" stroke="white" d="M-55 0 0-27 55 0 0 27Z"/>
      </g>)}
      <path fill="none" stroke="white" strokeWidth="3" d="M220 164h16l7-8 12 17 8-9h17"/>
    </svg>
  )
}

export default function App() {
  return (
    <>
      <header><div className="wrap bar">
        <strong><span aria-hidden="true">✚</span> CareLedger-Pro</strong>
        <small>Research prototype</small>
      </div></header>
      <main>
        <section className="hero">
          <div className="wrap intro">
            <div>
              <b>Healthcare research platform</b>
              <h1>CareLedger<span>-Pro</span></h1>
              <p>Explore how three simulated hospitals could build prediction models together while keeping patient records at each site.</p>
              <a href="#research">Explore research <span aria-hidden="true">↓</span></a>
            </div>
            <Network />
          </div>
        </section>
        <section id="research" className="wrap">
          <h2>Research areas</h2>
          <div className="cards">
            {topics.map(([title, description, detail, icon]) => (
              <article key={title}>
                <svg aria-hidden="true" viewBox="0 0 24 24"><path d={icon}/></svg>
                <h3>{title}</h3>
                <p>{description}</p>
                <details><summary>Learn more<span className="sr"> about {title}</span></summary><p>{detail}</p></details>
              </article>
            ))}
          </div>
        </section>
      </main>
      <footer className="wrap"><strong>Research only.</strong> Clinical validity has not been established. Do not use for patient care.</footer>
    </>
  )
}
