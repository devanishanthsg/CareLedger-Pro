# M14 Task 06 · Federated learning interface

Monish · Reviewer Nishanth · feature/m14-frontend-ui · Base 74ebbe5d8470c7f1d63b5b6751b045c1ecf9c930

From frontend run npm.cmd run dev -- --host 127.0.0.1 --port 5183 --strictPort. Open http://127.0.0.1:5183/login and select a workspace, then Federated learning.

## Local behavior

Administrator starts with diabetes, five training rounds, one local epoch and all three simulated sites. Whole-number ranges 1–20 and 1–5 are provisional UI limits only. At least two distinct listed participants are required. Each edit clears the preview. Reset or leaving the page restores defaults. Sample-weighted FedAvg is a read-only label. No algorithm runs and no session is created.

The preview uses shared study metadata and site identities. Draft participants are independent of Task 04 participation settings. Cross-page demonstration state integration belongs to Task 12. Selection implies neither eligibility nor connectivity.

Hospital A, B and C see their own training availability, assigned round, global model and update state without administrator controls. All seven planned stages are idle. Session history is empty. No metrics, transactions or model updates exist. No raw records, persistence or service calls were added. The demonstration guard supplies no production authorization. M07–M10 remain pending and N08, G02 and G03 integration or approvals remain unconfirmed.

## Verification

- From frontend run node --test tests/architecture.test.js tests/hospitals.test.js tests/prediction.test.js tests/federated-learning.test.js. All 25 passed, including five new checks for defaults, reset, integer ranges, known participants and study previews.
- npm.cmd run build succeeded with Vite 8.4.6, 63 modules in 610ms. CSS 28.83 kB and JS 295.24 kB. Production preview used 127.0.0.1:4184 and the development smoke test used 127.0.0.1:5184.
- Final headless Chrome run passed 76 assertions. Tested three studies, both field limits, invalid entries, minimum participants, keyboard selection, error focus and associations, invalidation, reset, role boundaries, disabled controls, prior hospital directory and prediction interactions. A 12-round, two-epoch draft with three sites produced only a configuration summary.
- All four workspaces passed document and control width checks at 320, 375, 768, 1024, 1280 and 1440px. Full-page desktop and mobile captures are outside Git. Physical devices and screen readers were not tested.
- Manrope and Inter loaded locally. Reduced motion suppressed the preview entrance and checkbox transitions. Corrected a shared card background override and checked computed forest background with white headings and sage labels in all workspaces (14.51 and 11.88 to 1). No console errors or external HTTP requests.
- Baseline project 62,057,574 bytes, frontend 61,596,573, source 211,542, build 440,841 and shared cache 926,692,515. No new dependencies, fonts or external assets. Cost ₹0.
