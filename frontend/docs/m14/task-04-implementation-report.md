# M14 Task 04 · Hospital management

Monish · Reviewer Nishanth · feature/m14-frontend-ui · Base 7d2d4c0b3ccaf26865a25f5a5395793bf8921638

## Use the demo

From frontend run npm.cmd run dev -- --host 127.0.0.1 --port 5183 --strictPort. Open http://127.0.0.1:5183/login, select Administrator and choose Hospital management. The existing /admin/hospitals route retains its demo guard. Without a workspace selection the app returns to the selector.

The mock directory starts with Hospital A and B enabled and C disabled to demonstrate both filter states. DEMO-A, DEMO-B and DEMO-C are local examples only. Search is case-insensitive and intersects with the participation filter. Totals always cover the full directory. Expand a row to review details. Confirm a change or cancel with Escape. A changed row leaves the list if it no longer matches the filter. Reset requires confirmation and clears search and filter choices.

React holds changes only while this page is mounted. Leaving the page restores defaults. Participation has no effect on navigation permissions. No real authorization, API, database, patient information or credentials are involved. Registration remains disabled pending a backend connection and G03 approval. G02 and M13 peer approval also remain unconfirmed.

## Evidence

- node --test tests/architecture.test.js tests/hospitals.test.js passed nine architecture checks and four directory tests with no failures or skips. Coverage includes identity, case and whitespace normalization, combined filters, immutable toggles and derived counts.
- npm.cmd run build succeeded with Vite 8.4.6, 53 modules in 583ms. CSS 23.27 kB and JS 284.90 kB, gzip 6.10 and 90.15 kB respectively.
- Chrome rendered the three entries on the development server. Production preview completed 42 browser assertions including selector and administrator navigation, all three hospital restrictions, direct unselected access, keyboard focus, cancellation and Escape restoration, search, filters, empty recovery, details, counts, both toggle directions and reset. No external HTTP requests or console errors were observed.
- Checked expanded directory and confirmation widths at 320, 375, 768, 1024, 1280 and 1440px without horizontal overflow. Local Manrope and Inter loaded. Reduced motion suppressed sampled animations and transitions. Desktop and mobile screenshots captured outside Git. Physical devices and screen readers were outside this run.
- Loading and error fallbacks were inspected in source only. Normal synchronous fixtures produce neither delays nor backend failures.
- Before and after the build, excluding this report and publication metadata, logical project bytes were 61,981,468 and 62,002,105. Frontend was 61,547,244 and 61,567,881. Source grew 10,215 bytes. Shared npm cache remained 926,692,515 bytes. No new dependencies or assets. Cost ₹0.
