import HospitalNetwork from '../../assets/HospitalNetwork'
import { EmptyState } from '../../components/feedback/States'
import { Badge, Button, Card } from '../../components/ui/Controls'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import TrainingDraft from '../../features/federated-learning/TrainingDraft'
import TrainingEvidence from '../../features/federated-learning/TrainingEvidence'
import { method } from '../../features/federated-learning/configuration'
import '../../styles/federated-learning.css'

const stages = [
  'Global model distribution', 'Local hospital training', 'Model update submission',
  'Update validation', method, 'Updated global model', 'Blockchain audit commitment',
]

function Availability({ admin, label }) {
  return <Card as="section" className="training-status">
    <h2>{admin ? 'Training availability' : label + ' · Local training'}</h2>
    <dl>
      <div><dt>Global model</dt><dd>Unavailable</dd></div>
      <div><dt>{admin ? 'Current round' : 'Assigned round'}</dt><dd>None assigned</dd></div>
      <div><dt>{admin ? 'Orchestration' : 'Local training'}</dt><dd>Not connected</dd></div>
      {!admin && <div><dt>Update submission</dt><dd>Unavailable</dd></div>}
    </dl>
    <p>Training requires a connected service and an approved model.</p>
    <div className="actions">
      <Button disabled>{admin ? 'Start training' : 'Train locally'}</Button>
      {!admin && <Button disabled>Submit update</Button>}
    </div>
  </Card>
}

export default function FederatedLearningPage() {
  const { workspace } = useDemoWorkspace()
  const admin = workspace.role === 'admin'
  return <div className="learning">
    <span className="eyebrow">{workspace.label} · Research preview</span>
    <h1>Federated learning</h1>
    <p>{admin ? 'Plan a study across simulated sites without starting a training session.'
      : 'Review training availability for this simulated hospital only.'}</p>
    <div className="learning-grid">
      <div>
        {admin && <TrainingDraft />}
        <Availability admin={admin} label={workspace.label} />
        <Card as="section">
          <h2>Session history</h2>
          <EmptyState message="No training sessions or round updates are available." />
        </Card>
      </div>
      <Card as="section" className="planned-workflow">
        <h2>Planned workflow</h2>
        <figure>
          <HospitalNetwork />
          <figcaption>Concept only · Three sites share model updates with a coordinator.</figcaption>
        </figure>
        <p>The design keeps raw datasets at each hospital. Federated learning alone cannot guarantee privacy.</p>
        <ol>{stages.map(stage => <li key={stage}><span>{stage}</span><Badge variant="neutral">Not started</Badge></li>)}</ol>
      </Card>
    </div>
    <TrainingEvidence workspace={workspace} />
  </div>
}
