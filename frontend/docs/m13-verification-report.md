# M13 Task 09 verification report

Monish · feature/m13-frontend-init · Task 08 input 3e1e6ea0514564e27616057fcb63658775d5312f

Implementation tested and ready for Nishanth's review. No formal approval recorded. This report covers fresh Task 09 checks. Publication checks 74–77 are recorded in the accompanying execution report after this document is committed. See the [guide](testing-guide.md) and [handover](m13-handover.md).

## Consolidated checklist

Each numbered item below passed except 51, which was unavailable. Checks 1–73 comprise 72 passes and one not performed. Each grouped item includes its subchecks below. These are mixed manual, browser, source and automated checks, not 72 automated tests.

| IDs | Verification and findings |
| --- | --- |
| 1–6 | Compared plans with implementation, inspected folders and component responsibilities, confirmed shared layouts and centralized metadata, resolved imports and built production assets. |
| 7–10 | Installed tree valid, approved packages only, lock versions consistent, CSS tokens reused. |
| 11–17 | Public shell, 13 components, 14 routes, four workspaces, both menus and both shared-route layouts exercised. |
| 18–24 | Both role denials, direct loads, Back/Forward, refresh, exit, workspace switching and error recovery passed. |
| 25–30 | Titles, heading focus, breadcrumb return, sidebar expand/collapse and collapsed names passed. |
| 31–39 | Tablet selection, mobile open/close, Escape, restored focus, both Tab boundaries, inert background, close on selection and breakpoint transition passed after correction. |
| 40–44 | Correct site, planned counts, disconnected states, simulation banner and research disclaimer observed. |
| 45–50 | Keyboard, focus after correction, names/labels, landmarks, representative contrast and reduced-motion rules passed. |
| 51 | Not performed. Browser controls offered viewport and visibility but no media preference emulation. No OS preference change. |
| 52–59 | Six widths, overflow checks and console inspection passed. |
| 60–65 | Source inspection for secrets, patient data, persistence, external requests and unsafe HTML plus loopback listener inspection passed within the limits below. |
| 66–73 | Build, preview, deep links, role denial, Node regression suite, documentation, resource limits and ignore rules passed. |

## Architecture and dependency inspection

Reviewed the M13 frontend changes from develop merge base 5c334b973636bb5aad64d7ba833f92bcde9053f0. All 32 JS, JSX and CSS files were reachable from main.jsx with no detected import cycles. Vite also resolved the production graph. App only composes providers, CSS and route rendering. The browser shell, workspace context and shared components remain separate. No duplicate feature implementations were found. Two navigation presentations use the same route metadata. Sidebar icon lookup relies on display labels. CSS imports put base rules before component and dashboard overrides. No duplicate desktop/mobile trigger regression at the six widths.

Current implementation uses plain CSS, local SVG and the demonstration context. Deferred libraries, layout differences, lack of API adapters and approval boundaries are listed in the handover. The route inventory is unchanged.

Node 24.19.0, npm 11.17.0. React and React DOM 19.3.1, react-router-dom 7.18.8, Vite 8.4.6, @vitejs/plugin-react 6.4.0. npm ls --all exited 0. All 24 installed package directories checked against the lock matched. All 50 locked package entries had npm registry URLs and integrity fields. Optional platform packages need not all be present. npm audit reported 0 info, low, moderate, high or critical findings. No upgrades, fixes or installs.

## Components and accessibility

A temporary Vite entry rendered the real components and was removed before build. Browser observations and DOM checks passed for each row.

| Component | Evidence |
| --- | --- |
| Button | Primary, secondary, outline, ghost, danger. Small/medium/large heights 44/44/54 px. Native disabled and disabled href controls resisted focus and click with no callback or hash change. |
| Card | Flat, raised and default computed shadows differed. |
| StatCard | Nullish value displayed Unavailable and zero stayed 0 in an isolated test. |
| Badge | Success, warning, information, error and neutral labels and colors. |
| Input | Label, hint and error associated by ID, aria-invalid set, disabled field could not focus. |
| LoadingState | Loading text and polite status. |
| EmptyState | Empty text and polite status. |
| ErrorState | Alert and Try again click invoked callback. |
| SimulationBanner | Explicit simulation text and status. |
| ResearchDisclaimer | Research-only and clinical limitation text. |
| Header | Brand and prototype label. |
| Footer | Research disclaimer present. |
| Container | Shared width wrapper used by fixture and app. |

The keyboard sequence Home → Demo workspaces → Enter opened the selector. All three disclosures opened with Enter and closed with Space. The diagram exposes an alternative describing three simulated hospitals and a shared model. Inspected h1 and section headings, main, named navigation, breadcrumb, status, alert and current-page markup. No actual screen-reader session or full WCAG audit.

Computed-style sRGB contrast ratios included primary 5.17:1, secondary and simulation 17.85:1, outline 8.72:1, ghost 8.34:1, danger 6.47:1, success 6.73:1, warning 6.15:1, info 7.15:1, error 6.80:1, neutral 8.40:1 and disabled input border 3.86:1. White drawer focus against navy uses the same 17.85:1 pair. Applying the reduced-motion rule bodies in the fixture yielded 0s transition and no spinner animation. This is not preference emulation.

Two defects were reproduced and corrected. Skip to content focused main but suppressed its outline. Production retest showed a solid navy outline. Resizing an open drawer to desktop previously focused body. At 320 → 1024 px the modal now closes and the visible desktop button receives focus. At 375 and 320 px reverse and forward Tab wrapped; Escape and explicit dismissal restored the trigger. A background Exit attempt left the modal and workspace intact. Selecting a feature closed the drawer and focused its heading.

## Browser route and workspace matrix

| Route | Selection and observed result |
| --- | --- |
| / | Public landing, illustration and disclosures |
| /login | Four explicit demo choices |
| /admin | Administrator dashboard, three planned sites and three planned tasks |
| /hospital | A, B and C dashboards with selected identity and no other site's identity |
| /admin/hospitals | Administrator site management placeholder |
| /learning | Administrator cross-site and Hospital A site participation |
| /hospital/prediction | Hospital A placeholder without predictions |
| /models | Administrator metadata, A and C site-specific availability |
| /admin/blockchain | Administrator ledger placeholder |
| /analytics | Administrator comparison and Hospital A local aggregates |
| /admin/monitoring | Administrator service placeholder |
| /admin/audit | Administrator audit placeholder |
| /403 | Both forbidden history transitions, workspace recovery and direct error screen |
| /404 | Unknown URL and direct screen, Return home worked |

Administrator had eight named destinations, including in compact mode. Each hospital uses the same five-entry policy. Checked the expanded A menu and C drawer. Site B → C left only C references. H1 focus, active sidebar metadata and route titles were checked across the feature tour. Overview titles follow route metadata. Audit → Back → monitoring → Forward → audit worked. Breadcrumb returned to administrator overview. Training rounds, model versions and blockchain connections were unavailable. There were no measured results.

### Exact responsive matrix

Each row was measured at **320, 375, 768, 1024, 1280 and 1440 CSS px**, height 920. All 60 combinations showed zero horizontal document overflow. No sampled heading, paragraph, list item, card, link or button showed more than 2 px excess scroll width. Inspected representative screenshots in the execution session. Narrow viewport testing provided reflow evidence, not a separate zoom-level test.

| Page | Workspace | All six widths |
| --- | --- | --- |
| Landing | Public | Pass |
| Selector | Public | Pass |
| Administrator overview | Administrator | Pass |
| Hospital overview | Hospital A | Pass |
| Hospital overview | Hospital B | Pass |
| Hospital overview | Hospital C | Pass |
| Learning | Administrator | Pass |
| Analytics | Hospital A | Pass |
| Forbidden | Hospital A | Pass |
| Not found | Public | Pass |

The mobile trigger appeared below 1024 px and the collapse control at 1024 px and above. The tablet drawer navigated to Model registry. Browser console inspection returned no warnings or errors.

## Production and security

Development and preview were reused. Windows showed listeners only on 127.0.0.1 ports 5173 and 4173 for these services. HTTP 200 at both roots and preview /admin/audit and /unknown-m13. Preview served the SPA fallback. With no selection /admin/audit, /hospital/prediction and /analytics settled on /login, unknown paths on /404. Verified both dashboard types. Hospital revisiting audit and administrator revisiting prediction landed on /403. Exit returned home, Back did not restore a role and Hospital B reload cleared selection.

Source and diff review found no credentials, patient content, fake tokens, sensitive storage, app cookies, tracking, backend calls, unsafe HTML insertion or invented results. Preview script and stylesheet origins were loopback. The fixture reported no off-origin resources. This was not a packet capture, penetration test or backend security assessment. No server authorization or hospital isolation is implemented. Generated files and .env are ignored.

```text
vite v8.4.6 building client environment for production...
✓ 47 modules transformed.
dist/index.html                   0.41 kB │ gzip:  0.28 kB
dist/assets/index-B_H5OAMo.css   12.53 kB │ gzip:  3.57 kB
dist/assets/index-Bw9K8ffZ.js   273.92 kB │ gzip: 87.09 kB
✓ built in 521ms
```

The 521 ms is build duration only. Generated bytes were 419, 12,534 and 273,927 respectively.

```text
node --test tests/architecture.test.js
ℹ tests 9
ℹ suites 0
ℹ pass 9
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 246.7908
```

The nine passing cases cover documented route inventory and uniqueness, unknown choices, shared descriptions and identities, four workspace policies, version consistency and import reachability.

## Resource evidence

Baseline in bytes: project 61,350,224 including .git 119,725, frontend 61,203,375 including src 42,377, tests 0, docs 24,884, README 270, node_modules 60,817,532 and dist 286,736. Post-build src 42,709, tests 4,212, dist 286,880 and node_modules unchanged. Temporary fixture 3,504 bytes removed. Shared npm cache 926,745,670 → 926,749,008, a 3,338-byte increase conservatively attributed to verification. No caches deleted. See execution report for final self-inclusive documentation and Git totals.
