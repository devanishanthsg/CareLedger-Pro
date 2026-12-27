import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import OverviewPanels from '../shared/OverviewPanels'

export default function HospitalOverviewPage() {
  const { workspace } = useDemoWorkspace()
  return (
    <>
      <h1>{workspace.label} dashboard</h1>
      <p>Review the prediction studies and local training planned for this simulated site.</p>
      <OverviewPanels />
    </>
  )
}
