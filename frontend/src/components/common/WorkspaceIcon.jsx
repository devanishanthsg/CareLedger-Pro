const icons = {
  'overview': 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  '/admin/hospitals': 'M4 21V3h16v18z M9 10h6m-3-3v6 M10 21v-4h4v4',
  '/hospital/prediction': 'M2 12h5l3-8 4 16 3-8h5',
  '/learning': 'M9 2h6v6H9z M2 16h6v6H2z M16 16h6v6h-6z M12 8v4l-7 4m7-4 7 4',
  '/models': 'M2 7l10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5',
  '/analytics': 'M4 20V9m8 11V4m8 16v-7',
  '/admin/blockchain': 'M12 2 3 6v6q0 6 9 10 9-4 9-10V6z M8 12l3 3 5-6',
  '/admin/monitoring': 'M2 3h20v14H2z M12 17v4m-5 0h10 M5 10h4l2-4 3 8 2-4h3',
  '/admin/audit': 'M5 3h14v18H5z M9 8h6m-6 4h6m-6 4h4',
}

export default function WorkspaceIcon({ name }) {
  return <svg className="workspace-icon" viewBox="0 0 24 24" aria-hidden="true">
    <path d={icons[name]} />
  </svg>
}
