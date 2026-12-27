import { useRef, useState } from 'react'
import { Card, Badge } from '../../components/ui/Controls'
import WorkspaceIcon from '../../components/common/WorkspaceIcon'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { histories, nextTab, tabs } from '../../features/blockchain/explorer'
import RecordHistory from '../../features/blockchain/RecordHistory'
import VerificationPanel from '../../features/blockchain/VerificationPanel'
import LedgerOverhead from '../../features/blockchain/LedgerOverhead'
import '../../styles/blockchain.css'

export default function BlockchainExplorerPage({ panels } = {}) {
  const { workspace } = useDemoWorkspace()
  const [active, setActive] = useState(0)
  const buttons = useRef([])

  function navigate(event, index) {
    const next = nextTab(index, event.key)
    if (next === null) return
    event.preventDefault()
    setActive(next)
    buttons.current[next].focus()
  }

  return <div className="explorer">
    <span className="eyebrow">{workspace.label} · Research preview</span>
    <h1>Blockchain explorer</h1>
    <p>Inspect the planned audit trail for model updates. No blockchain service is connected.</p>
    <section className="ledger-network">
      <div>
        <h2><WorkspaceIcon name="/admin/blockchain" />Network connection</h2>
        <Badge variant="neutral">Not connected</Badge>
      </div>
      <p>Planned consensus engine · CometBFT</p>
      <dl>{['Block height', 'Finalized transactions', 'Validator availability'].map(label =>
        <div key={label}><dt>{label}</dt><dd>Unavailable</dd></div>)}</dl>
    </section>
    <Card>
      <div className="ledger-tabs" role="tablist" aria-label="Explorer views">
        {tabs.map((tab, index) => <button key={tab} type="button" role="tab"
          ref={node => { buttons.current[index] = node }}
          id={'ledger-tab-' + index} aria-controls={'ledger-panel-' + index}
          tabIndex={index === active ? 0 : -1} aria-selected={index === active}
          onClick={() => setActive(index)} onKeyDown={event => navigate(event, index)}>{tab}</button>)}
      </div>
      {tabs.map((tab, index) => <section key={tab} role="tabpanel" tabIndex={0}
        aria-labelledby={'ledger-tab-' + index} id={'ledger-panel-' + index} hidden={active !== index}>
        {active === index && (histories[tab] ? <RecordHistory history={histories[tab]} /> : <VerificationPanel />)}
      </section>)}
    </Card>
    <LedgerOverhead workspace={workspace} panels={panels} />
  </div>
}
