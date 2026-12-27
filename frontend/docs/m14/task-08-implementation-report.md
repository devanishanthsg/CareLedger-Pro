# M14 Task 08 · Blockchain explorer

Monish · Reviewer Nishanth · feature/m14-frontend-ui · Parent 4014644121b19882c8078143d7447a2ac7c10402

From frontend run npm.cmd run dev -- --host 127.0.0.1 --port 5183 --strictPort. Open http://127.0.0.1:5183/login and choose Administrator then Blockchain explorer.

## Scope

The existing /admin/blockchain demonstration guard remains in place. Production authorization requires backend enforcement. The planned CometBFT integration is disconnected. Block height, finalized transaction count and validator information remain unavailable. The Transactions and Blocks tabs disable search and filtering until records are available.

The reusable history component accepts pre-authorized display fields only. Transaction details cover identifier, associated block height, category, session and round references, finalization and confirmation time. Block details cover identifier, height, timestamp, previous reference and transaction count. These labels do not prescribe an RPC format. Future adapters must authorize and redact data before rendering.

The Verification tab separates application audit evidence from consensus commitments. No hash, proof, finality or verification result is generated. Verification stays disabled pending an approved verifier, proof and trusted commitment. N09–N13 and G02–G03 remain pending or unconfirmed. No blockchain, backend, model, dependency or persistence changes.

## Evidence

- From frontend run node --test tests/*.test.js and npm.cmd run build. All 40 tests passed including nine new explorer tests. Vite 8.4.6 transformed 72 modules in 760ms. CSS 34.85 kB and JavaScript 307.07 kB.
- Chrome rendered the explorer on development port 5184 and production preview port 4184. The preview passed 74 assertions with zero console errors or external HTTP requests. Each hospital lacked the explorer link and was redirected to /403 on attempted in-app direct access.
- Tested all three tabs at 320, 375, 768, 1024, 1280 and 1440px. No horizontal page overflow. Checked arrow wrapping, Home, End, visible focus, selected state, reduced motion, local fonts, disabled verification, empty evidence and prior feature navigation. Six screenshots captured outside Git. Physical phones and screen readers were not tested.
- Isolated stationery fixtures exercised both tables and details in Chrome. At 320px, a 320-character identifier stayed inside the page with scroll and client widths of 305px. Filtering reduced two entries to one and cleared selection. Combining search and filter produced no matches. Reset then search selected the matching list entry. Loading and error states were tested through rendered component markup.
- Logical project bytes before and after build (excluding report and publication) were 62,135,122 and 62,160,004. Frontend was 61,648,394 and 61,673,276. Source increased by 12,362 bytes. Shared npm cache held at 926,692,515 bytes. Cost ₹0.
