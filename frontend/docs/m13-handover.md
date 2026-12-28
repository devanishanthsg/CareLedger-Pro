# M13 handover for Nishanth

Owner Monish · Review pending · Branch feature/m13-frontend-init

The M13 prototype is ready for module review. G01 was approved. G02 and G03 final approval remain unconfirmed. The earlier initialization checklist is a planning record. Monish authorized isolated prototype development and the current dependencies. This does not approve backend contracts or clinical use.

## Review sequence

- Follow the [setup](../README.md) and [testing guide](testing-guide.md). Review [current evidence](m13-verification-report.md) and reproduce the menu, focus and history cases.
- Compare the full branch against the shared develop merge base. The initial documents also belong to the separate documentation PR #4. Check overlap before integration and preserve that review history.
- Review route scope, hospital-specific wording, drawer focus and the missing-data states. Record findings and an explicit review decision. No approval is implied.

## Implementation boundaries

App composes the router and context. AppRoutes maps routeConfig to public pages or DemoRouteGuard and the shared dashboard. Navigation, Sidebar and OverviewPanels consume the same access predicate. PublicLayout hosts error recovery. DashboardLayout handles the drawer and thin wrappers supply scope. Buttons, cards, badges, fields and feedback are shared. The existing design uses CSS tokens and inline SVG. Tailwind CSS, Recharts and Lucide React require separate adoption decisions.

The design documents describe future session guards, service adapters, charts and mobile behavior. The prototype uses a demo chooser at /login, drawer navigation below 1024 px including tablets, a wrapping public header and no service layer. It clears identity on reload. It does not restore protected deep links or implement real sign-in. Keep the demonstration context out of eventual authorization decisions.

## M14 readiness

Isolated UI work can build on the shell following review and applicable approvals. Keep feature implementations under feature-specific modules and use the existing route metadata. Before integration agree on G02 boundaries and G03 scope, JSON schemas, errors, provenance, session expiry and server authorization. FastAPI must enforce permissions and site isolation. Do not present planned counts as results, persist patient inputs or silently replace failed API data. Do not start charts, live prediction, training or ledger integration under this handover.

Known maintenance risks include display names as sidebar icon keys, separate public and dashboard link renderers and a static focus loop designed for buttons and links only. Revisit those when adding controls. Future hosting must support SPA fallback. Actual assistive-technology and reduced-motion preference checks remain follow-up items.

## Proposed PR

**M13 — Review frontend foundation, demo navigation and responsive dashboards**

Review the React/Vite foundation, shared design system, 14 route definitions, four in-memory workspace previews and responsive dashboard shell. Includes keyboard focus corrections, dependency-free Node regression checks, reproducible browser steps and scope limitations. Please verify role transitions and navigation, then record review feedback. No backend functionality, authentication or measured research outcomes are included.
