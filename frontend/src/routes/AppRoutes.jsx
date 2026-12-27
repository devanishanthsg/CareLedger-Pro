import { useEffect } from 'react'
import { Navigate, Route, Routes, useLocation } from 'react-router-dom'
import PublicLayout from '../layouts/PublicLayout'
import AdminLayout from '../layouts/AdminLayout'
import HospitalLayout from '../layouts/HospitalLayout'
import AdminOverviewPage from '../pages/admin/AdminOverviewPage'
import HospitalManagementPage from '../pages/admin/HospitalManagementPage'
import BlockchainExplorerPage from '../pages/admin/BlockchainExplorerPage'
import HospitalOverviewPage from '../pages/hospital/HospitalOverviewPage'
import PredictionPage from '../pages/hospital/PredictionPage'
import { useDemoWorkspace } from '../context/DemoWorkspaceContext'
import WelcomePage from '../pages/public/WelcomePage'
import LoginPage from '../pages/public/LoginPage'
import ErrorPage from '../pages/errors/ErrorPage'
import PlaceholderPage from '../pages/shared/PlaceholderPage'
import FederatedLearningPage from '../pages/shared/FederatedLearningPage'
import ModelRegistryPage from '../pages/shared/ModelRegistryPage'
import AuditLogsPage from '../pages/admin/AuditLogsPage'
import SystemMonitoringPage from '../pages/admin/SystemMonitoringPage'
import ResearchAnalyticsPage from '../pages/shared/ResearchAnalyticsPage'
import DemoRouteGuard from './DemoRouteGuard'
import { routes } from './routeConfig'

const features = {
  '/admin/audit': AuditLogsPage,
  '/admin/monitoring': SystemMonitoringPage,
  '/analytics': ResearchAnalyticsPage,
  '/admin/blockchain': BlockchainExplorerPage,
  '/models': ModelRegistryPage,
  '/learning': FederatedLearningPage,
  '/admin/hospitals': HospitalManagementPage,
  '/hospital/prediction': PredictionPage,
}

function WorkspacePage({ route }) {
  const { workspace } = useDemoWorkspace()
  const admin = workspace.role === 'admin'
  const Layout = admin ? AdminLayout : HospitalLayout
  const Overview = admin ? AdminOverviewPage : HospitalOverviewPage
  const Feature = features[route.path] ?? PlaceholderPage
  return (
    <Layout route={route}>
      {route.overview ? <Overview /> : <Feature route={route} />}
    </Layout>
  )
}

function page(route) {
  if (route.access === 'public' || route.access === 'error') {
    const PublicPage = route.access === 'error' ? ErrorPage : route.path === '/' ? WelcomePage : LoginPage
    return <PublicLayout><PublicPage route={route} /></PublicLayout>
  }
  return <DemoRouteGuard route={route}><WorkspacePage route={route} /></DemoRouteGuard>
}

export default function AppRoutes() {
  const { pathname } = useLocation()
  useEffect(() => {
    window.scrollTo(0, 0)
    const heading = document.querySelector('main h1')
    if (heading) {
      heading.tabIndex = -1
      heading.focus({ preventScroll: true })
    }
  }, [pathname])
  return (
    <Routes>
      {routes.map(route => (
        <Route key={route.path} path={route.path} element={
          <><title>{route.title + ' | CareLedger-Pro'}</title>{page(route)}</>
        } />
      ))}
      <Route path="*" element={<Navigate replace to="/404" />} />
    </Routes>
  )
}
