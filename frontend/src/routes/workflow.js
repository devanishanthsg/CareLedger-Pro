import { predictionTasks } from '../features/prediction/tasks.js'
import { routes, canPreview, workspaces } from './routeConfig.js'

const steps = new Map([
  ['/admin/hospitals', ['/learning']],
  ['/learning', ['/models']],
  ['/models', ['/admin/blockchain', '/hospital/prediction']],
  ['/admin/blockchain', ['/admin/audit']],
  ['/hospital/prediction', ['/analytics']],
  ['/analytics', ['/admin/monitoring']],
])

export function relatedPage(path, workspace) {
  const allowed = route => canPreview(route, workspace)
  if (!routes.some(route => route.path === path && allowed(route))) return
  return routes.find(route => steps.get(path)?.includes(route.path) && allowed(route))
}

export const signedOut = { workspace: null, study: predictionTasks[0] }

// Only canonical demo identities and study definitions may outlive a page.
export function demoSession(session, action) {
  if (action.type === 'exit') return signedOut
  if (action.type === 'select' && workspaces.includes(action.workspace)) {
    return { ...signedOut, workspace: action.workspace }
  }
  if (action.type === 'study' && session.workspace) {
    const study = predictionTasks.find(task => task.id === action.id)
    if (study && study !== session.study) return { ...session, study }
  }
  return session
}
