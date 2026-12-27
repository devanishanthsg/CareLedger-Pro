# M14 Task 11 — Audit logs

Monish · Peer review by Nishanth · feature/m14-frontend-ui

Baseline 6ad5b86743df824192ba7ab6b11669e8c3f70267 was clean and synchronized.
AppRoutes now maps /admin/audit to AuditLogsPage inside the existing administrator guard. All 14 routes remain. Hospitals A, B and C had no audit link and were redirected to /403 on attempted in-app access.

## Review and data boundaries

Choose Administrator at /login and open Audit logs. Simulation Mode remains active. The disconnected view shows four unavailable totals, no synchronization time and disabled filters, paging and export. Connected empty collections show zero. Loading and errors suppress prior rows. No production records or API are included.

The provisional records module projects authorized display fields only. Search considers event ID, actor, category, description, outcome and integrity. Apply combines these with exact selections and inclusive UTC calendar bounds. Clear resets filters and pagination. Ten rows per page is a local presentation choice. A native modal shows selected metadata and references. Text is React-escaped. No record writes or downloads.

Summary counts assume a complete supplied collection. Alerts count explicit verification failures. Security totals require an authorized count for nonempty collections. A verified label requires explicit upstream confirmation alongside the status. Neither a successful operation nor a transaction ID proves integrity. The UI performs no cryptographic verification. Future integration requires server authorization, redaction, confirmed taxonomy and evidence semantics. G02 and G03 remain unconfirmed. N05, N06, N08, N10, N11, N12 and N13 remain integration dependencies.

## Verification

- 66 of 66 automated tests passed, including 11 new audit tests. No failures, cancellations, skips or pending tests. Duration 1384.2509 ms.
- Chrome passed 39 assertions with no console errors or external HTTP requests. Production preview on port 4184 checked the disconnected view, disabled controls, labels, focus, reduced motion and hospital restrictions. No horizontal overflow at 320, 375, 768, 1024, 1280 or 1440 px. Inter and Manrope loaded.
- An isolated in-memory Vite test on port 5184 supplied synthetic records for page changes, no matches, reset, visible keyboard focus, modal entry and Escape focus restoration at 1440 and 375 px. Screenshots of the production view are outside Git. No physical device or assistive technology certification.
- Vite 8.4.6 built 83 modules in 417 ms. JS 324.68 kB (100.74 gzip), CSS 41.83 kB (9.12 gzip).
- Source grew by 12,582 bytes, tests by 4,909 and dist by 9,519. Shared npm cache stayed at 926,692,515 bytes. Before documentation and publication the project used 62,279,331 bytes and frontend 61,752,379 bytes. Publication receipt includes final Git growth.
- No backend, dependency, lockfile, persistence or external integration changes. Build output and installed dependencies remain ignored.
