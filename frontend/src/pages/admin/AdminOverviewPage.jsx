import { StatCard } from '../../components/ui/Controls'
import { workspaces } from '../../routes/routeConfig'
import OverviewPanels, { tasks } from '../shared/OverviewPanels'

export default function AdminOverviewPage() {
  const sites = workspaces.filter(item => item.role === 'hospital')
  return (
    <>
      <h1>Administrator dashboard</h1>
      <p>Explore the planned setup for collaborative healthcare research. Counts describe the study design, not live activity.</p>
      <div className="stats">
        <StatCard label="Planned hospitals" value={sites.length} />
        <StatCard label="Planned prediction tasks" value={tasks.length} />
      </div>
      <OverviewPanels />
    </>
  )
}
