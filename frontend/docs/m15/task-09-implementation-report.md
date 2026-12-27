# M15 Task 09 · Final verification and handover

Monish · Reviewer Nishanth · [Inventory and checklist](module-completion-report.md) · [Evidence handover](integration-handover.md)

The initial clean feature/m15-research-visualization branch matched origin at feb2adfab2011e176fddeb4f1ccd6f6d11c89e7f. The official remote was https://github.com/devanishanthsg/CareLedger-Pro.git. M14 baseline 390bf0bfcac4363beaed70ad28b4b59fbcc9e061. The final commit and post-publication sizes are recorded in the execution receipt.

## Findings and corrections

1. A local probe returned 501 participation and communication rows. Added pre-render limits for federated trajectories, participation and resources, the shared shell, matrix dimensions and repeated ledger and analytics runs. The participation and weight cards count toward the eight-panel training budget. Rejections explain the applicable limit and avoid partial results.
2. Nested rounds could declare a different experiment or scope from the parent. The training view now withholds conflicting evidence.
3. A hospital score release could also render a supplied matrix and its total. The display now requires explicit countsApproved before showing hospital matrix counts. An upstream release review is still mandatory.

Limits apply to each supplied data series (500 observations), repeated comparison groups (four runs per metric), and dynamic panel collections (eight per view). Fixed views have smaller bounds, including three method arms, three contributors and one partition pair. Matrix labels and row count are separately bounded. Limits do not represent measured capacity.

## Validation evidence

| Check | Verification |
|---|---|
| Numbers, ranges, units | Measurement tests reject nonfinite, string, negative and mismatched input. Fractions, percent, ms, seconds, bytes and MiB covered. |
| Zero and absence | Separate zero, missing, undefined and invalid paths across scores, counts, resource and timing observations. |
| Comparison and provenance | Matched and mismatched cohorts, seeds, methods, timing windows, work definitions, incompatible third arms and insufficient evidence tested. |
| Bounds and immutability | Ordered supplied intervals, compatible levels and units. Aggregate seed comparison checks caller order is unchanged. |
| Rendering | Shared feedback, scoped tables, legend shapes, details, IDs, size limits, keyboard focus and SVG sizing checked. |
| Isolation | Site-specific selectors, denied administrator routes, count approval and nested scope mismatch checked. No backend access-control claim. |

## Routes and workspace matrix

Every row passed the six-width reflow checks. A, B and C refer to distinct demonstration identities. The three hospitals share the same route policy.

| Route | Administrator | Hospital A | Hospital B | Hospital C | Evidence |
|---|---|---|---|---|---|
| / | Public | Public | Public | Public | Landing and exit |
| /login | Public | Public | Public | Public | Switch and session reset |
| /admin | Yes | No | No | No | Administrator overview |
| /hospital | No | Yes | Yes | Yes | Scoped overview |
| /admin/hospitals | Yes | No | No | No | Management |
| /learning | Yes | Yes | Yes | Yes | Disabled training and local submission |
| /models | Yes | Yes | Yes | Yes | Study selection and reset |
| /hospital/prediction | No | Yes | Yes | Yes | Selected study and disabled prediction |
| /analytics | Yes | Yes | Yes | Yes | Scope selectors and history |
| /admin/blockchain | Yes | No | No | No | Explorer and denied hospital navigation |
| /admin/monitoring | Yes | No | No | No | Telemetry disconnected and hospitals denied |
| /admin/audit | Yes | No | No | No | Export disabled |
| /403 | Recovery | Recovery | Recovery | Recovery | Forbidden route |
| /404 | Recovery | Recovery | Recovery | Recovery | Unknown path |

The table describes policy. The browser exercised allowed workflows and selected denial cases. Automated route tests supplement the browser checks.

## Execution

From frontend, node --test "tests/*.test.js" passed 160 tests including five new tests, zero failures, skipped, cancelled or todo, 3527.8605 ms. npm.cmd --offline --logs-max=0 run build completed with Vite 8.4.6 and 102 transformed modules. Both local Vite development and production preview used loopback.

| Final Chrome run | Passed assertions |
|---|---:|
| Navigation, four identities, access, selectors, history, drawer, logout and unavailable states | 159 |
| 27 route and workspace combinations × 320, 375, 768, 1024, 1280 and 1440 px | 162 |
| Five isolated populated groups at those six widths including semantic tables and reduced motion | 81 |
| 200% browser zoom, 1280 px window, 631 CSS px inner width, device pixel ratio 2, authorized workflows and all five populated groups | 57 |

All four final runs had zero recorded console errors, warnings or external HTTP requests. Earlier harness attempts encountered a focus timing failure, a port collision, a wrong switch selector and a zero clientWidth on nested SVG. The actual nested marker bounding width was 14 px. Reruns used settled focus, separate sessions, the topbar switch and rendered bounds. No physical device, spoken screen reader, cross-browser certification, live service, performance benchmark or full WCAG assessment was performed.

Temporary screenshots outside Git use M15-09-production-{learning,analytics,blockchain,monitoring} and M15-09-synthetic-{ML,FL,BC,RE,optional} at 375 and 1440 px. Populated views used in-memory Vite modules with synthetic stationery inputs. No harness file was written to the project. No tested fixture markers in built JS. Source review found no new data collection, browser persistence, unsafe HTML, secrets, raw records, invented results or unauthorized exports. Manifests, lockfile, backend and routes are unchanged from M14. No dependency installation or external vulnerability audit was performed.

## Build and storage

| Build | Duration ms | JS kB / gzip | CSS kB / gzip | Output bytes |
|---|---:|---:|---:|---:|
| M14 Task 14 | 420 | 326.08 / 101.20 | 40.44 / 9.01 | 492103 |
| M15 Task 08 | 457 | 370.97 / 115.65 | 44.13 / 9.64 | 540684 |
| M15 Task 09 | 465 | 372.38 / 116.01 | 44.13 / 9.64 | 542097 |

Single build timings vary. Output grew by 1413 bytes from Task 08 and 49994 bytes from M14. M14 reported pre-publication project and frontend footprints of 62360103 and 61771168 bytes. See the [M14 report](../m14/task-14-implementation-report.md).

| Logical bytes | Task 09 start | After build before handover documents and commit |
|---|---:|---:|
| Project | 62777523 | 62783444 |
| Frontend | 62012043 | 62017964 |
| Source | 352929 | 355016 |
| Tests | 86656 | 89077 |
| Git | 738356 | 738356 |
| node_modules | 60817233 | 60817233 |
| Shared npm cache | 926692515 | 926692515 |

No additional expenditure. Source grew 2087 bytes. The D drive had 69211054080 bytes free after verification. No training, blockchain processing or telemetry collection was performed.
