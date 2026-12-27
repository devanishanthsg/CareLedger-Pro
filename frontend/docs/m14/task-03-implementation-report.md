# M14 Task 03 · Workspace selection and dashboards

Monish · Reviewer Nishanth · feature/m14-frontend-ui · Parent fed6e55e455a06b6c40eed8f15f718d1e0235839

## What changed

The selector presents one administrator and three hospital previews. The shared dashboard keeps its desktop rail, native modal drawer, breadcrumbs and in-memory workspace selection. A shared SVG component maps existing path metadata to icons. Both surfaces reuse the local mark, Inter body type, Manrope headings and shared forest, sage and canvas tokens. Counts use tabular numerals. Optional 180ms lifts and 200ms entrances respect reduced motion.

Administrator counts describe the three planned sites and three prediction tasks. Training, model and ledger availability are explicitly disconnected or unavailable. Hospitals get only local context and four allowed shortcuts. Seven shortcuts are available to administrators. The simulation provides no real authorization or hospital isolation. No clinical results, credentials, patient data, new endpoints or dependencies were added. G02, G03 and M13 peer approval remain unconfirmed.

## Verification

From frontend run node --test tests/architecture.test.js and npm.cmd run build. Start npm.cmd run dev -- --host 127.0.0.1 --port 5183 --strictPort and open http://127.0.0.1:5183/login. To inspect the build run npm.cmd run preview -- --host 127.0.0.1 --port 4184 --strictPort after stopping any test preview.

- Nine architecture tests passed, zero failed or skipped. Vite 8.4.6 built 49 modules in 676ms. CSS 20.39 kB and JavaScript 278.93 kB, gzip 5.61 and 88.61 kB respectively.
- Headless Chrome rendered development and production preview. The preview run completed 74 assertions. Landing page launch, cards and disclosures remained present. All 14 routes were exercised, including wrong-role redirects and unknown path recovery. Exit returned home and reload cleared the choice.
- Selector, administrator and hospitals A, B and C each passed width checks at 320, 375, 768, 1024, 1280 and 1440px. No document overflow or overflowing tested headings, buttons, navigation, cards or links. Desktop and mobile screenshots were captured outside Git for selector, administrator and Hospital A.
- Verified sidebar collapse and expansion, active pages, breadcrumb return, drawer selection, forward and reverse Tab containment, visible focus, Escape restoration, close action and resize to desktop. Reduced motion suppressed sampled transitions and animations. Both fonts loaded locally. Zero console errors and zero external HTTP requests were observed.
- Opaque sRGB contrast is 14.51 to 1 for white on forest, 11.88 for sage on forest, 13.47 for forest on canvas and 7.04 for muted text on canvas. Chrome emulation does not cover physical devices or screen readers.
- Logical bytes before and after build, excluding this report and publication metadata, were 61,953,676 to 61,962,873 for the project, 61,534,918 to 61,544,115 for frontend, 185,895 to 190,689 for source and 420,497 to 424,900 for dist. Shared npm cache stayed at 926,692,515 bytes. No new font or standalone image files. Cost ₹0.
