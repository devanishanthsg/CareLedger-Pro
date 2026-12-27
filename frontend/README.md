# CareLedger-Pro frontend

M13 is a local research prototype for three simulated hospitals. It does not provide clinical predictions, authentication or backend authorization. Peer review by Nishanth is pending.

## Run locally

Verified with Node.js 24.19.0 and npm 11.17.0 on Windows. From the shared repository root in PowerShell, enter the frontend and install the locked dependencies only on an approved fresh setup. npm ci replaces existing node_modules. Skip it when reusing a verified installation.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Open the printed loopback address (normally http://127.0.0.1:5173/). Select Demo workspaces and preview Administrator or Hospital A, B or C. The workspace label opens the selector again. Selection is React memory only. Refresh clears it and Exit demo returns home. A role preview grants no real permissions.

From frontend in another terminal run

```powershell
node --test tests/architecture.test.js
npm.cmd run build
npm.cmd run preview -- --strictPort
```

Preview normally uses http://127.0.0.1:4173/. Stop each process with Ctrl+C. Serve dist using a host that falls back to index.html for client-side page URLs. Serve actual assets directly and keep any future API paths outside that fallback.

## Implementation

React and JSX compose a BrowserRouter and demo context. Route metadata drives public and workspace navigation, thin role layouts share a dashboard, and shared components use plain CSS tokens and local SVG. Only the landing page, demo selector, dashboards and recovery screens have dedicated content. Other research pages are placeholders. Tailwind CSS, Recharts and Lucide React remain deferred. The planned Fetch service adapters and FastAPI integration await approved contracts.

Keep the frontend within 700 MB including attributable cache growth and builds. Target 3 GB overall with a 4 GB ceiling, at least 1 GB free and zero expenditure. Do not commit local caches, generated assets, credentials or patient records.

See [testing guide](docs/testing-guide.md), [verification evidence](docs/m13-verification-report.md) and [handover](docs/m13-handover.md). The [architecture](docs/architecture.md), [design system](docs/design-system.md), [routes](docs/routes.md) and [initialization checklist](docs/initialization-checklist.md) retain their original planning and approval context.
