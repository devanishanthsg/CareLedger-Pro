# M15 Task 02 — Shared accessible visualization foundation

Monish · Review by Nishanth · feature/m15-research-visualization

Baseline 7a010885422d3ec71b1b453098aeca0d33d526a8 was clean and synchronized. All four planning documents were checked. The existing analytics convergence card now uses the shared unavailable presentation with the same heading and message. This keeps the module reachable from the application entry point without enabling research plots.

## Internal component conventions

The [component module](../../src/components/visualization/Visualization.jsx) and [styles](../../src/styles/visualization.css) use existing Card, feedback components, design tokens and local fonts. These props are provisional and do not define transport or scientific validation rules.

| Component | Inputs and responsibility |
| --- | --- |
| Visualization | title, optional description, unit, source, provenance, state, message, onRetry, series, rows, caption, rowHeading and optional renderPlot. Unique heading and description IDs name a section. The optional trusted renderer receives rows, series and unit. Use only redundant noninteractive graphics with a responsive SVG viewBox. The table carries the numerical meaning. |
| VisualizationFeedback | state, message and onRetry select shared loading, empty, unavailable, disconnected or error feedback. An error offers retry only when supplied. |
| DataTable | caption, unit, rowHeading, series and rows. One common unit, unique series labels and one row label per observation. Values follow series order. Finite numbers including zero display directly. The explicit string “undefined” denotes a mathematically undefined reading. Missing, null and nonfinite values show Unavailable. |
| Legend | series entries have a label and optional symbol. Static visible names accompany SVG circles, squares, triangles or diamonds. Use the same order and symbols for future marks and directly label repeated symbols. No hover dependency. |
| MeasurementDetails | provenance allows study, experiment, model, seed, dataset, partition and timestamp. Omit absent fields. Native details and summary work with keyboard and touch. |

Available empty arrays show an empty collection. Missing collections show unavailable. Ambiguous or missing series and missing units block populated tables. Other states hide old rows, plot, source and provenance. A named focusable region keeps wide tables scrollable. Source omissions display Unavailable. Description strings are escaped by React.

## Verification

- Node built-in runner passed 91 tests (78 existing and 13 new) in 1959.3 ms, no failures, cancellations, skips or pending tests. See [visualization tests](../../tests/visualization.test.js).
- Chrome passed 26 assertions across the production placeholder and an in-memory Vite test module. Synthetic stationery values, all six states, a decorative SVG, long metadata, table headers, focus, Enter, Space and reduced motion were exercised. At 320, 375, 768, 1024, 1280 and 1440 CSS pixels the document had no horizontal overflow. The disclosure met the 44 px target. Desktop and mobile screenshots remain outside Git. No temporary harness files were written.
- A separate production preview regression run passed 140 workflow assertions across all four workspaces. Both runs reported zero console errors, warnings or external HTTP requests. No physical touchscreen or spoken screen reader tests were performed.
- Vite 8.4.6 transformed 86 modules in 431 ms. Output 496,718 bytes (+4,615). JS 329.17 kB (102.13 gzip), CSS 41.96 kB (9.27 gzip). Test fixture labels were absent from production JS. Source grew 6,132 bytes and tests 4,545 bytes. Shared npm cache remained 926,692,515 bytes. Publication receipt records final Git growth.
- No change to routes, authorization, backend, packages, lockfile or assets. No sensitive persistence, exports or network integration. Only supply authorized redacted display data. The renderer is trusted application code. It must not use untrusted HTML or interactive descendants in its hidden graphic. G03, G07 and server authorization remain pending.

Scientific comparison and measurement validation are reserved for Task 03. No disease chart, production fixture or real experiment has been introduced.
