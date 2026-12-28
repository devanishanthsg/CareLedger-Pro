import { BrowserRouter } from 'react-router-dom'
import { DemoWorkspaceProvider } from './context/DemoWorkspaceContext'
import AppRoutes from './routes/AppRoutes'

// Deployment hosts must serve index.html for client routes, including deep links.
export default function App() {
  return (
    <BrowserRouter>
      <DemoWorkspaceProvider>
        <AppRoutes />
      </DemoWorkspaceProvider>
    </BrowserRouter>
  )
}
