# Proposed frontend routes

M13 Task 03 | Monish and Nishanth review required

For current behavior see the [M14 verification matrix](m14/task-14-implementation-report.md). The paths and role labels below are implemented in the demo. Login selects a workspace in memory. References to signed-in roles, restoration, HTTP responses, service data and operations describe future integration only.

These are browser paths. REST paths and authentication are pending G03. Role access is a proposal for G02 and G03 review. Each page has one canonical path. Shared pages inherit the signed-in role's layout and scope.

| Page | Path | Access | Purpose and boundary |
| --- | --- | --- | --- |
| Landing page | / | Public | Explain the research scope and simulated hospitals. Link to login. |
| Login | /login | Public | Start the approved sign-in flow. Keep errors generic. |
| Administrator dashboard | /admin | Administrator | Summarize platform health, site participation and recent audit activity. |
| Hospital dashboard | /hospital | Hospital | Show the current site's participation, available models and prediction entry point. |
| Hospital management | /admin/hospitals | Administrator | Inspect the three simulated hospitals and their status. Changes require approved operations. |
| Federated learning | /learning | Both | View round progress. Administrators see authorized participation across sites. Hospitals see their own participation. |
| Healthcare prediction | /hospital/prediction | Hospital | Choose diabetes, heart disease or 30-day hospital readmission. Show only the current request's output. |
| Model registry | /models | Both | Administrators inspect version metadata. Hospitals see only models available to their site. |
| Blockchain explorer | /admin/blockchain | Administrator | Inspect approved ledger references and reported verification status. Exclude patient payloads. |
| Research analytics | /analytics | Both | Filter aggregates by task and period. Cross-site comparison is administrator-only. |
| System monitoring | /admin/monitoring | Administrator | Inspect service availability and last update times. Hide internal diagnostics. |
| Audit logs | /admin/audit | Administrator | Filter paginated, redacted events by period and type. |

## Dedicated error screens

These two routes sit outside the 12 functional pages and sidebar menus. Render them without protected data or further guard redirects.

| Screen | Path | Trigger | Recovery |
| --- | --- | --- | --- |
| 403 Unauthorized (Forbidden) | /403 | Known but disallowed route, invalid role or missing required site scope, or HTTP 403 | Show “Access denied” and link to an authorized dashboard or public home. |
| 404 Not Found | /404 | Unmatched browser path | Link to public home without echoing the unknown path. |

Send unmatched paths to /404. A missing API resource on a valid page uses local feedback. Keep HTTP 401 on the login flow.

## Shared hospital scope

FastAPI must restrict /learning to the hospital's participation, /models to its permitted versions and /analytics to its own aggregates. Never download other hospitals' data for client-side filtering. Reject cross-site requests even on direct navigation. For /hospital/prediction, keep the research-only disclaimer visible before submission and with results as specified in the design system.

## Navigation

- Public header links to the landing page and login.
- Administrator sidebar groups Overview (dashboard, hospital management), Research (federated learning, model registry, research analytics) and Operations (blockchain explorer, system monitoring, audit logs).
- Hospital sidebar groups Overview (dashboard), Prediction (healthcare prediction, model registry) and Research (federated learning, research analytics).
- Both means Administrator or Hospital. Use the same route definitions for desktop links, mobile links and guards. Mark the active page, show the current scope and offer sign-out in the header. Keep the public landing page reachable.

## Direct navigation and session transitions

1. Resolve the session before mounting protected content or issuing page requests. While pending, display a neutral loading shell. If resolution fails, offer retry and keep protected data hidden.
2. Direct signed-out visitors to /login. After login, restore only a recognized, authorized internal path without sensitive parameters. Otherwise open /admin or /hospital according to the resolved role. Signed-in visits to /login follow the same dashboard rule.
3. Deny unknown roles and missing hospital scope. Show an access-denied state for disallowed paths and offer the permitted dashboard when available. Unknown paths show a page-not-found state with a safe home link.
4. On session expiry or HTTP 401, clear protected state and return to login. On HTTP 403, clear affected data and show access denied. Sign-out cancels requests and clears the session view before navigation.

Frontend route guards guide navigation only. FastAPI must independently authorize every request. Hospital scope comes from the authenticated server session. A URL parameter or filter cannot grant access to another site. Administrator access does not imply permission to submit hospital predictions or view patient records.

## Review checks

Try each path signed out and under each role, including direct links and browser history. Verify the opposite dashboard is denied. Repeat shared routes for each simulated hospital and confirm the previous site's data never appears. Verify that a hospital cannot obtain another site's data through changed filters. Review shared visibility, management actions and prediction permissions before implementation.

See [architecture.md](architecture.md) and [design-system.md](design-system.md).
