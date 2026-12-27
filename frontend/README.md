# CareLedger-Pro frontend

M14 is a local research demonstration across three simulated hospitals. Status is under peer review by Nishanth. There is no clinical execution, production authentication or server authorization.

## Run locally

Verified with Node.js 24.19.0 and npm 11.17.0 on Windows. From the shared repository root in PowerShell, enter the frontend and install the locked dependencies only on an approved fresh setup. npm ci replaces existing node_modules. Skip it when reusing a verified installation.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Open the printed loopback address (normally http://127.0.0.1:5173/). Select Launch Workspace and preview Administrator or Hospital A, B or C. The workspace label opens the selector again. Selection is React memory only. Refresh clears it and Exit demo returns home. A role preview grants no real permissions.

From frontend in another terminal run

```powershell
node --test "tests/*.test.js"
npm.cmd run build
npm.cmd run preview -- --strictPort
```

Preview normally uses http://127.0.0.1:4173/. Stop each process with Ctrl+C. Serve dist using a host that falls back to index.html for client-side page URLs. Serve actual assets directly and keep any future API paths outside that fallback.

## Implementation

React 19.3.1, React DOM 19.3.1 and React Router DOM 7.18.8 use Vite 8.4.6 with @vitejs/plugin-react 6.4.0. The UI uses JSX, plain CSS, local Inter and Manrope fonts and local SVG. The development and preview servers bind to loopback. The test command above runs all 11 suites with Node's built-in runner. There is no npm test script.

All 12 pages and both error screens have dedicated interfaces. Review the [M14 route and feature matrix](docs/m14/task-14-implementation-report.md) and [module handoff](docs/m14/module-completion-report.md). Study choices follow related pages in memory. Switching workspaces resets the choice. Live training, prediction, verification, telemetry and exports remain unavailable pending approved integrations. Use only synthetic nonclinical test inputs.

Keep the frontend within 700 MB including attributable cache growth and builds. Target 3 GB overall with a 4 GB ceiling, at least 1 GB free and zero expenditure. Do not commit local caches, generated assets, credentials or patient records.

See the [testing guide](docs/testing-guide.md). The [architecture](docs/architecture.md), [design system](docs/design-system.md), [routes](docs/routes.md) and [M13 handover](docs/m13-handover.md) preserve historical planning and approval context.
