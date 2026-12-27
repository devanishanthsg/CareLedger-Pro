import { Navigate } from 'react-router-dom'
import { useDemoWorkspace } from '../context/DemoWorkspaceContext'
import { canPreview } from './routeConfig'

// Preview navigation only. A future backend must authorize every request.
export default function DemoRouteGuard({ route, children }) {
  const { workspace } = useDemoWorkspace()
  if (!workspace) return <Navigate replace to="/login" />
  if (!canPreview(route, workspace)) return <Navigate replace to="/403" />
  return children
}
