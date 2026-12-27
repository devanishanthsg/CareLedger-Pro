import { BrowserRouter } from 'react-router-dom'
import { DemoWorkspaceProvider } from './context/DemoWorkspaceContext'
import PublicLayout from './layouts/PublicLayout'
import AppRoutes from './routes/AppRoutes'
import './styles/navigation.css'

// Deployment hosts must serve index.html for client routes, including deep links.
export default function App() {
  return (
    <BrowserRouter>
      <DemoWorkspaceProvider>
        <PublicLayout><AppRoutes /></PublicLayout>
      </DemoWorkspaceProvider>
    </BrowserRouter>
  )
}
