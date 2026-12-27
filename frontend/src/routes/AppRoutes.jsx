import { Navigate, Route, Routes } from 'react-router-dom'
import WelcomePage from '../pages/public/WelcomePage'
import LoginPage from '../pages/public/LoginPage'
import ErrorPage from '../pages/errors/ErrorPage'
import PlaceholderPage from '../pages/shared/PlaceholderPage'
import DemoRouteGuard from './DemoRouteGuard'
import { routes } from './routeConfig'

function page(route) {
  if (route.path === '/') return <WelcomePage />
  if (route.path === '/login') return <LoginPage />
  if (route.access === 'error') return <ErrorPage route={route} />
  return (
    <DemoRouteGuard route={route}>
      <PlaceholderPage route={route} />
    </DemoRouteGuard>
  )
}

export default function AppRoutes() {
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
