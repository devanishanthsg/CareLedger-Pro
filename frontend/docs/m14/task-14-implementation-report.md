# M14 Task 14 — Final verification

Monish · Reviewer Nishanth · Under peer review

Clean synchronized baseline 369bb4b2b04987f4e9ea390b0a7b86adaad43a2a on feature/m14-frontend-ui at https://github.com/devanishanthsg/CareLedger-Pro.git. The local workspace is D:\CareLedger-Pro. No source changes were required.

## Route, workspace and feature matrix

Open means the interface rendered. Deny means in-session navigation reached /403. A hard load starts without an identity, so all ten protected paths go to /login. The remaining four paths render directly. An unknown path reached /404.

| Path | Admin | A | B | C | Observed behavior or test coverage |
| --- | --- | --- | --- | --- | --- |
| / | Open | Open | Open | Open | Anchor targets, methodology, FAQ structure and workspace launch |
| /login | Open | Open | Open | Open | Four choices, home link and switching |
| /admin | Open | Deny | Deny | Deny | Seven shortcuts and current navigation |
| /hospital | Deny | Open | Open | Open | Four shortcuts and selected site identity |
| /admin/hospitals | Open | Deny | Deny | Deny | Participation confirmation, cancellation and local change announcement |
| /learning | Open | Open | Open | Open | Administrator configuration preview and reset. Training and site submission disabled |
| /hospital/prediction | Deny | Open | Open | Open | Three tasks per site, model and schema unavailable, execution disabled |
| /models | Open | Open | Open | Open | Study carried to permitted related page. No trained artifact |
| /admin/blockchain | Open | Deny | Deny | Deny | Verification tab, inclusion check disabled, no transactions asserted |
| /analytics | Open | Open | Open | Open | All three categories show unavailable evidence. Site scope and study continuity |
| /admin/monitoring | Open | Deny | Deny | Deny | Disclosure, ten unavailable metrics and disabled refresh |
| /admin/audit | Open | Deny | Deny | Deny | Read-only disconnected state, no body rows, filters and export disabled |
| /403 | Open | Open | Open | Open | Access denied and overview recovery |
| /404 | Open | Open | Open | Open | Direct and unknown-path recovery |

Back and Forward retained current scope. Exit followed by Back returned to selection for each identity. Browser history never authenticated a new visit. The demo guard checks canonical workspace objects. It provides no server authorization.

## Reproducible results

Follow [setup](../../README.md) and [test instructions](../testing-guide.md). Node 24.19.0 and npm 11.17.0. The legacy architecture command passed 9 tests, included in the full 78. The full run took 1585.0687 ms and the repeat after route documentation edits took 1518.1104 ms.

```text
tests 78
pass 78
fail 0
cancelled 0
skipped 0
todo 0
```

Node tests cover missing and malformed definitions, required and categorical values, distinct labels and values, finite numbers, submission gating, zero versus unavailable, comparison compatibility, read-only audit display and integrity evidence. Synthetic fixtures stay in tests. There were no missing baseline tests or product corrections needing new regression tests.

| Production preview run | Assertions passed |
| --- | ---: |
| Chrome route matrix | 23 |
| Chrome 200% zoom matrix | 23 |
| Chrome public and recovery routes under four identities | 16 |
| Chrome workflow and history | 140 |
| Chrome hard loads, denied paths, logout, storage and feature checks | 70 |
| Chrome keyboard and accessibility tree | 16 |
| Edge workflow and history | 140 |
| Edge keyboard and accessibility tree | 16 |

444 browser assertions passed. No captured console errors, warnings or external HTTP requests. This counts repeated checks in separate runs. Development smoke and production preview used isolated loopback Vite servers. Screenshots are local temporary evidence only. For each path use M14-14-final-{name}-{width}.png in the Windows temporary directory, with landing for / and the last path segment otherwise. Widths are 375 and 1440.

## Layout and accessibility

At each of 320, 375, 768, 1024, 1280 and 1440 px, Chrome checked 23 protected views, landing and login without selection, two recovery views and all four public/recovery paths per identity. The 258 samples include repeated recovery states. No document overflow or flagged overlap between sampled main controls, missing labels, skipped heading levels or clipping in sampled text. Internal table scrolling is intentional. A separate 27-view pass at 200% Chrome zoom used a 1280 px window, 631 CSS px inner width and device pixel ratio 2.

Keyboard checks covered visible focus, opening a named hospital dialog, initial Cancel focus, Escape, restored focus, status feedback and mobile drawer selection. Both browser accessibility trees exposed the switch link, search field, scope selector, table and dialog names. Reduced motion suppressed tested transitions. Relative luminance ratios from the CSS tokens were 14.51 for white on forest, 11.88 for forest on sage, 7.04 for muted on canvas, 4.76 for control borders on white, 7.58 for focus on white and 3.07 for the teal active accent on sage.

The browser runs used headless Chromium engines. Physical devices, non-Chromium browsers and spoken screen-reader output were not tested. Windows Narrator was installed but the desktop automation adapter provided no speech capture. No WCAG certification or exhaustive visual review is claimed.

## Build, resources and security

Vite 8.4.6 transformed 84 modules in 420 ms. Output totaled 492,103 bytes.

| Asset | kB | Gzip kB |
| --- | ---: | ---: |
| index.html | 0.49 | 0.32 |
| mark-CURs_V3q.svg | 0.24 | 0.19 |
| helix-DQEFQ2qf.svg | 51.93 | 15.10 |
| manrope-B6Sd7_ZV.woff2 | 24.53 | — |
| inter-B-_oQOMI.woff2 | 48.36 | — |
| index-B2sg1N2x.css | 40.44 | 9.01 |
| index-BACgySBL.js | 326.08 | 101.20 |

Offline npm ls --all exited 0. Optional integrations were absent. No repeated package names at separate lockfile paths or unnecessary output assets were identified. No online vulnerability audit or load benchmark was run. No package, backend, contract or application changes. Source scanning and browser checks found no secret pattern, unsafe HTML injection, sensitive persistence or external integration. No medical data, fake events, results or verification successes were added.

Initial bytes were 62,360,103 project, 61,771,168 frontend, 561,811 Git, 492,103 dist, 280,102 source, 60,817,233 node_modules and 926,692,515 shared npm cache. Final post-commit totals and branch hash are recorded in the execution receipt.

Documentation corrections cover the outdated placeholder description, login instructions, architecture-only test command, old landing controls, branch and distinction between implementation and future contracts. See [module completion](module-completion-report.md).
