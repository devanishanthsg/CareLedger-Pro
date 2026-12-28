export const workspaces = [
  { role: 'admin', label: 'Administrator' },
  ...['A', 'B', 'C'].map(site => ({ role: 'hospital', label: 'Hospital ' + site })),
]

export const routes = [
  { path: '/', title: 'Healthcare research', access: 'public', nav: 'Home' },
  { path: '/login', title: 'Choose a demo workspace', access: 'public', nav: 'Demo workspaces' },
  { path: '/admin', title: 'Administrator overview', access: 'admin', nav: 'Overview', overview: true,
    description: 'Review participation across the three simulated hospitals and follow platform activity.' },
  { path: '/hospital', title: 'Hospital overview', access: 'hospital', nav: 'Overview', overview: true,
    description: 'Review participation and available models for this simulated hospital.' },
  { path: '/admin/hospitals', title: 'Hospital management', access: 'admin',
    description: 'Inspect the participation status of simulated hospitals.' },
  { path: '/hospital/prediction', title: 'Healthcare prediction', access: 'hospital',
    description: 'Explore diabetes, heart disease and 30-day readmission prediction tasks. No predictions are generated here.' },
  { path: '/learning', title: 'Federated learning', access: 'both',
    description: 'Review training rounds and participation across sites.',
    hospital: 'Review only this hospital’s participation in training rounds.' },
  { path: '/models', title: 'Model registry', access: 'both',
    description: 'Compare research model versions and their metadata.',
    hospital: 'Review only model versions made available to this hospital.' },
  { path: '/analytics', title: 'Research analytics', access: 'both',
    description: 'Compare aggregate research measures across sites.',
    hospital: 'Review this hospital’s aggregates without cross-site comparisons.' },
  { path: '/admin/blockchain', title: 'Blockchain explorer', access: 'admin',
    description: 'Review ledger references and verification status for model updates.' },
  { path: '/admin/monitoring', title: 'System monitoring', access: 'admin',
    description: 'Check service availability and update times.' },
  { path: '/admin/audit', title: 'Audit logs', access: 'admin',
    description: 'Review redacted events by period and type.' },
  { path: '/403', title: '403 — Access denied', access: 'error' },
  { path: '/404', title: '404 — Page not found', access: 'error' },
]

export function canPreview(route, workspace) {
  return workspaces.includes(workspace) &&
    (route.access === 'both' || route.access === workspace.role)
}

export function overview(workspace) {
  return routes.find(route => route.access === workspace.role && route.overview).path
}
