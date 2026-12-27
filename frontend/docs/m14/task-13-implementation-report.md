# M14 Task 13 — Visual polish and accessibility

Monish · Review by Nishanth · feature/m14-frontend-ui

Clean synchronized baseline 380249028db4147d180a7ce1d80b8860d5422745. The implementation keeps existing React components, routes, workspace guards and local assets. The reference served as general direction from the brief. No external assets were fetched.

## Findings and changes

- The 403 and 404 headings fell back to system fonts. Shared typography now uses Manrope for headings and branding and Inter for body text, controls and data. The hero uses a smaller maximum and looser tracking. Headings wrap with more line height.
- Repeated control rules differed across analytics, audit, ledger, directory, training, registry and prediction. Shared fields now set size, spacing, input boundaries and invalid and disabled styles. Common cards, table captions, metric hierarchy, badge palette, simulation strips, dialog backdrops and buttons use consistent tokens. Wide comparisons retain intentional internal scrolling.
- The final landing action could inherit a navy hover fill under forest text. A specific sage hover fill keeps the action readable. Focus has a dark outline and light separation on light surfaces. Dark panels retain light outlines. Breadcrumb targets are taller.
- The workspace switch now includes its purpose in the accessible name. The menu button references its dialog and excludes decorative glyphs. Hospital confirmation previously opened before the selected site's title was committed. It now opens after the DOM update and clears pending state on close.
- Feedback retains live status or alert semantics and explicit labels. Missing values remain distinct from measured zero. No production authorization, telemetry, clinical data or backend behavior was added.

## Contrast and motion

Relative luminance calculations from CSS colors, rounded to two decimal places.

| Foreground | Background | Ratio | Use |
| --- | --- | --- | --- |
| #FFFFFF | #102E2B | 14.51 | Primary action |
| #102E2B | #F5F7F5 | 13.47 | Heading |
| #102E2B | #E1EBE4 | 11.88 | Active navigation and final action hover |
| #475569 | #F5F7F5 | 7.04 | Supporting text |
| #475569 | #E2E8F0 | 6.15 | Disabled action |
| #991B1B | #FEE2E2 | 6.80 | Error |
| #64748B | #FFFFFF | 4.76 | Input boundary |
| #115E59 | #FFFFFF | 7.58 | Focus outline |
| #0D9488 | #E1EBE4 | 3.07 | Active rail accent |

Card and link hover uses 150–180 ms transforms. Button press, navigation color, field boundaries and FAQ reveals use 160 ms. Drawer, headings and details enter over 180–200 ms. The hero enters over 240 ms and the one-time network reveal takes 260 ms. Reduced motion suppresses transitions and entry effects. The existing loading spinner is conditional on a loading state.

## Reproduction and evidence

Run node --test tests/*.test.js from frontend with glob expansion, then npm run build. The recorded run passed 78 tests including four shared component regressions, zero failures, skips, cancellations or pending tests in 1784.0025 ms. Vite 8.4.6 transformed 84 modules in 430 ms. CSS 40.44 kB (9.01 gzip), JS 326.08 kB (101.20 gzip).

Chrome production preview checked landing, selector, eight administrator destinations, five destinations for each hospital and both error screens. These 27 views cover all 14 paths. Each ran at 320, 375, 768, 1024, 1280 and 1440 CSS pixels before and after. The final 162 views had no document overflow, flagged heading gaps, missing field labels or clipping in sampled text elements. A separate 200% Chrome zoom pass checked all 27 views in a 1280 px window (631 CSS pixel inner width and device pixel ratio 2).

The two final sweeps each included 23 protected-route checks. Another 140 workflow assertions covered navigation, identity, study continuity, disabled controls, access denial, history and logout. A 16-check keyboard and accessibility-tree pass covered named fields, table and dialogs, initial focus, Escape, focus return, participation status and reduced motion. Zero console errors or external HTTP requests in these runs. Screenshots outside Git cover landing, login, both dashboards, prediction and audit at 375 and 1440 px before and after.

This is targeted WCAG 2.2 AA review. No screen reader speech, physical device, cross-browser or exhaustive contrast and forced-colors assessment was performed.

Source decreased by 1,377 bytes, tests grew 2,226 bytes and build output decreased by 1,287 bytes. Shared npm cache stayed at 926,692,515 bytes. Final storage and hashes are recorded in the publication receipt.
