# Visualization architecture · M15 Task 01

Monish · Peer review by Nishanth · Proposal only

The branch starts at M14 commit 390bf0bfcac4363beaed70ad28b4b59fbcc9e061. M14 remains under review. See the [inventory](visualization-inventory.md), [evidence rules](data-requirements.md) and [delivery plan](implementation-roadmap.md).

## Decision for review

Start with a semantic table for every view. Add CSS bars for simple magnitudes and native SVG for small point and line plots. Render confusion counts directly in a labelled HTML table with optional cell tint. This suits three sites, three methods and an offline CPU budget. Reconsider Recharts only if repeated interaction or scale handling becomes costly to maintain. No renderer is being installed or implemented here.

### Alternatives

| Question | CSS and HTML | React-rendered SVG | Recharts candidate |
| --- | --- | --- | --- |
| React fit | Ordinary JSX and shared styles | JSX elements and pure scale functions | React components. Check exact release and peers before adoption |
| Install and transitive cost | No extra packages | No extra packages | Additional peer and runtime dependency tree. Check lockfile churn and licenses |
| Production cost | Small styles expected | More local code for axes and hit testing | Imported chart and supporting modules may increase JS. Compare identical builds before choosing |
| Responsive use | Stacked rows and flexible labels | Recompute tick density from container width and reserve label space | ResponsiveContainer still needs a sized parent and narrow-layout testing |
| Accessibility | Native text, headers and keyboard controls | Author names, descriptions and focus handling | Test library semantics, keyboard handling and tooltip behavior. Keep independent table |
| Maintenance | Low for bars, unsuitable for arbitrary coordinates | Own scales, gaps, collisions and tests | Reuses axes and interactions but adds upgrades and integration work |

The [upstream manifest](https://github.com/recharts/recharts/blob/main/package.json) reviewed for planning includes React and React DOM 19 in its peer ranges and lists react-is. Runtime dependencies include Redux Toolkit, react-redux, reselect and victory-vendor, which can bring further transitive packages. The moving upstream branch does not establish compatibility of any particular published release. Existing pins are React and React DOM 19.3.1, React Router DOM 7.18.8, Vite 8.4.6 and React plugin 6.4.0. Neither manifest nor lockfile contains Recharts.

Measured M14 baseline from [final verification](../m14/task-14-implementation-report.md) is 492,103 bytes of build output, JS 326.08 kB (101.20 gzip) and CSS 40.44 kB (9.01 gzip). These are engineering measurements only. Relative cost judgments above are estimates. No candidate install size, bundle delta or runtime speed was measured. After explicit approval only, compare the same plot, dataset, build mode and toolchain. Record package counts, peer conflicts, installed bytes, incremental shared cache, raw and gzip initial and deferred chunks, resize behavior and keyboard parity. Reject regressions outside the approved budget. Do not charge the entire pre-existing shared cache to the project.

## Proposed integration

Keep existing routes, guards, demo context and feedback components. Use the existing study definitions. The analytics page owns study, partition, scope and category. Training history can host round views. The registry may link to authorized comparisons. Keep detailed ledger and monitoring views administrator-only. No new URL, persistence layer or public service is required.

1. A future feature adapter receives only authorized redacted aggregates after G03. It validates metadata and units, marks undefined or withheld measurements and groups compatible records. Reuse current analytics checks where applicable. Never relax a same-partition comparison to mix IID and non-IID.
2. Build a single ordered set of display rows for plot, legend, tooltip, narrative and table. Preserve original precision for ordering and accessible detail. Round only for display. Keep identities out of the renderer.
3. A shared figure container owns a visible title naming metric, study and scope, a concise finding or availability message, provenance, date and method notes. Render a chart only for compatible records. Compose the existing Card and feedback states rather than adding a dashboard layout.
4. A renderer receives display rows, domains and units. It may draw bars, points, intervals or lines. Label axes with quantity, scale and unit. Keep series order and symbols stable across panels. Show a legend with names, symbols and line patterns. Toggle controls, if needed, expose pressed state and never silently change totals.
5. The table remains available independently of hover. Include caption, scoped row and column headers, units, exact value, status and interval method. Use a named keyboard-scrollable region for wide tables. A static redundant illustration can be hidden from assistive technology. Otherwise name the SVG and describe the key pattern and limitations. Give interactive marks a keyboard equivalent through adjacent controls. Tooltips must support focus, pointer and tap, persist while hovered, dismiss on Escape and never contain unique information.

## State and layout

- Initial disconnected source shows unavailable evidence and disables dependent operations. A legitimate empty collection reports no observations. Filtered empty results offer reset. Authorization denial reveals no counts. Incompatible comparisons explain the blocking dimension without exposing restricted values.
- On identity, study, model, run or filter changes clear old rows, transient selections and tooltips immediately. Cancel pending requests or discard late responses by full selection identity. Loading uses aria-busy and a polite status. Errors use a safe alert and retry only where supported. Announce selection changes once, not every mark.
- Derive plots only for visible panels. Bound point counts through approved aggregation with disclosed bin boundaries, coverage and extrema. Never drop rare events silently. Avoid polling, remote assets, heavy animation and per-point listeners on large series.
- Use forest #102E2B on off-white #F5F7F5 or white #FFFFFF, sage #E1EBE4 for supporting surfaces and teal #0D9488 for accents. Use Manrope headings, Inter labels and tabular numerals. Target 4.5 to 1 text contrast and 3 to 1 meaningful graphical boundaries. Pair color with labels and shapes.
- At 320 and 375 px use one column, wrapped legends and fewer ticks or table-only presentation. At 768 px expand only when labels fit. At 1024, 1280 and 1440 px allow paired panels with aligned scales. Test 200% zoom, focus visibility and forced colors. Disable optional entrance transitions under reduced motion. Never animate missing values from zero.
