# M14 Task 05 · Healthcare prediction interface

Monish · Reviewer Nishanth · feature/m14-frontend-ui · Parent 1eb5aee89a3e5566a27866fa549744167e67a2c1

## Scope

From frontend run npm.cmd run dev -- --host 127.0.0.1 --port 5183 --strictPort. Open http://127.0.0.1:5183/login, choose Hospital A, B or C and open Healthcare prediction. The shared study definitions supply the public cards and hospital radio choices. Native arrow keys change the selected task and its guidance. A hospital and task key remounts the form and result subtree to clear transient state. The demonstration guard redirects administrators to /403. Backend authorization remains pending.

All three workflows are previews. No medical fields, thresholds, patient data, scores or predictions are supplied. No browser storage or service integration is used. Model and schema availability remain pending M01–M06 and approved contracts. G02, G03 and M13 peer approval are unconfirmed.

## Correction and test boundaries

The previous select supplied only a React key. Its option text became the default HTML value. Each option now sets an explicit value. The local UI definition accepts a simple string or a value and label pair. Validation checks distinct nonblank values, rejects malformed options and accepts only listed values. The original serialization assertion remains. An added test checks a different label and code. In an isolated Chrome fixture, required validation focused the select, then choosing Ruby red produced ink-2 in both the DOM and submit callback. The fixture was served in memory, outside the application build.

The generic numeric and categorical controls require a valid definition, ready model and submit handler. Only isolated tests supply stationery examples. Result component tests cover stale content suppression and a verified content slot. The live route always shows unavailable inputs, disabled submission and an empty result.

## Verification

- From frontend run node --test tests/architecture.test.js tests/hospitals.test.js tests/prediction.test.js. All 20 passed, 0 failed or skipped. The nine architecture tests cover all 14 routes. Four directory and seven prediction tests cover the feature logic and server-rendered form markup.
- npm.cmd run build succeeded with Vite 8.4.6, 59 modules in 607ms. JS 289.47 kB and CSS 25.78 kB. Run npm.cmd run preview -- --host 127.0.0.1 --port 4184 --strictPort for the production preview.
- Chrome rendered all three tasks in development. Production preview passed 46 assertions across landing, selector, dashboards, hospital management, administrator denial, hospital identities, workflow selection, keyboard focus, model and result states and reduced motion. No console errors or external HTTP requests. Manrope and Inter loaded locally.
- At 320, 375, 768, 1024, 1280 and 1440px all three task selections passed document and control overflow checks. Full-page mobile and desktop captures are outside Git. Physical devices and screen readers remain untested. Opaque forest on sage measures 11.88 to 1 and white on forest 14.51 to 1.
- Logical bytes before and after build excluding this report and publication metadata were 62,015,957 to 62,038,409 overall and 61,570,749 to 61,593,201 for frontend. Source grew 10,638 bytes. Shared npm cache remained 926,692,515 bytes. No new dependencies or assets. Cost ₹0.
