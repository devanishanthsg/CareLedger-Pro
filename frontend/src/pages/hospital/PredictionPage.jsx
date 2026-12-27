import { useState } from 'react'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { Card } from '../../components/ui/Controls'
import { ResearchDisclaimer } from '../../components/common/Site'
import { predictionTasks } from '../../features/prediction/tasks'
import PredictionForm from '../../features/prediction/PredictionForm'
import { ModelAvailability, PredictionResult } from '../../features/prediction/PredictionPanels'
import '../../styles/prediction.css'

export default function PredictionPage() {
  const { workspace } = useDemoWorkspace()
  const [task, select] = useState(predictionTasks[0])
  return <div className="prediction">
    <span className="eyebrow">{workspace.label} · Study preview</span>
    <h1>Healthcare prediction</h1>
    <p>Choose a study to explore its planned workflow. Each study needs an approved model and input definitions before it can run.</p>
    <fieldset>
      <legend>Prediction task</legend>
      <div className="study-options">
        {predictionTasks.map(item => <label key={item.id}>
          <input type="radio" name="study" value={item.id} checked={item === task} onChange={() => select(item)} />
          <svg viewBox="0 0 80 80" aria-hidden="true"><path d={item.path} /></svg>
          <strong>{item.title}</strong>
          <span>{item.question}</span>
        </label>)}
      </div>
    </fieldset>
    <ModelAvailability task={task} />
    <div className="study-panels" key={workspace.label + task.id}>
      <Card as="section">
        <h2>Study inputs</h2>
        <PredictionForm />
      </Card>
      <PredictionResult />
    </div>
    <ResearchDisclaimer> Do not enter patient information.</ResearchDisclaimer>
  </div>
}
