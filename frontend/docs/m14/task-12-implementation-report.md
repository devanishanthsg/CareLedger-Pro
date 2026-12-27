# M14 Task 12 — Cross-page demonstration interactions

Monish · Reviewer Nishanth · feature/m14-frontend-ui
Clean local and remote baseline 45f181636ae79ec26a679cb7e3447a130540f301.

## Interaction inventory

| Screen | Functional frontend interaction | Authorized navigation | Unavailable or dependent on approved data |
| --- | --- | --- | --- |
| Landing and selector | Mobile menu, FAQ disclosures, workspace selection | Home, research, collaboration, methodology, FAQ, launch workspace, public navigation | No real login |
| Dashboard shell | Collapse rail, mobile drawer, Escape, skip link, exit demo | Brand, workspace selector, sidebar, breadcrumbs, overview shortcuts | No authenticated session |
| Administrator overview | Review planned studies | Hospital management, learning, models, blockchain, analytics, monitoring, audit | Live counts and results |
| Hospital overviews | Review planned studies | Learning, models, prediction, analytics | Site measurements |
| Hospital management | Search, filter, clear, inspect, confirm or cancel local participation changes and reset | Learning | Registration and persistent updates |
| Learning | Administrator draft, validation links, local configuration preview and reset | Registry | Start training, train locally, submit update |
| Registry | Search, category, clear, study selection, hospital scope | Administrator to blockchain, hospitals to prediction | Version records, comparisons, management, verification and download |
| Prediction | Study selection | Analytics | Patient fields and execution |
| Analytics | Study, distribution, scope, category and comparison scrolling | Administrator to monitoring | Evidence, charts and export |
| Blockchain | Keyboard tabs | Audit logs | History search, filters, details and inclusion verification require evidence |
| Monitoring | Measurement disclosure | Workspace navigation | Refresh, events and trends |
| Audit | Read-only filters, paging and dialog when authorized records exist | Workspace navigation | Disconnected controls and export |
| 403 and 404 | Error explanation | Home, overview or workspace selector | No role escalation |

The landing page uses Explore Research and View methodology for learn-more actions. Existing shortcuts are retained. Related links require both the current page and destination to pass the same workspace check. All 14 route definitions remain intact.

## Session and data boundaries

Only canonical workspace and study objects live in the memory-based demo context. The last chosen study follows navigation, including changes from a matching registry filter. Empty search results leave it unchanged. Study IDs are allowlisted. Query parameters never select studies. Fresh workspace selection and exit reset to diabetes. Draft numbers, participant selections, prediction fields and page filters remain local. Hospital participation changes are independent of training configuration. No service calls, storage, credentials, fake results or new dependencies. G02, G03, authentication and server authorization remain pending.

## Verification before publication

- 74 automated tests passed including eight new workflow tests. No failures, skips, cancellations or pending tests. Duration 1418.7412 ms.
- Chrome production preview on port 4184 passed 140 workflow assertions and 88 additional assertions with zero console errors or external HTTP requests. Development smoke check ran on port 5184.
- All four identities exercised dashboard shortcuts, contextual links, title and heading focus, current navigation, disabled operations, mobile menu, history and access denial. Administrator heart selection reached the registry and analytics. Hospitals A, B and C carried heart, readmission and diabetes respectively through registry, prediction and analytics.
- Switching to Hospital B and going back to an administrator screen reached 403. Forward restored Hospital B. Exit followed by history navigation did not restore protected content. Unknown paths reached 404. An unexpected study query was ignored.
- No document overflow at 320, 375, 768, 1024, 1280 or 1440 px across administrator and Hospital A sidebar destinations. Registry checked at every width for all four identities. Checked keyboard activation, visible focus and reduced motion. Desktop and mobile screenshots are outside Git. No physical device or screen reader testing.
- Vite 8.4.6 built 84 modules in 444 ms. JS 325.84 kB (101.13 gzip), CSS 41.96 kB (9.14 gzip). Source grew 2,436 bytes, tests 3,297 and dist 1,292. Shared npm cache unchanged. Final storage and remote hash are in the publication receipt.
