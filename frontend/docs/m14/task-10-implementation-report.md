# M14 Task 10 — System monitoring

Monish · Peer review by Nishanth · feature/m14-frontend-ui

The clean local and remote baseline was 60177ac8f12eca31457f0a4f7bfc0f0bf61521db.
Previously AppRoutes used the shared placeholder for /admin/monitoring. The existing route and guard now lead to pages/admin/SystemMonitoringPage.jsx with features/monitoring/Telemetry.jsx, styles/monitoring.css and tests/monitoring.test.js. All 14 routes remain.

## Review

Choose Administrator on /login and open System monitoring. Expand or collapse Measurement details with Enter. Refresh stays disabled with a linked explanation. The six resource cards and four timing cards show Unavailable. Five services show Not connected. No outage, event or measurement time is inferred. Planning limits have a separate panel. Events and historical trends await approved evidence.

The shared StatCard preserves zero. Measurement rejects nonfinite, negative, nonnumeric and out-of-range percent readings. Service uses a fixed status vocabulary. Provenance accepts a valid Date for a verified update and displays UTC. Freshness is supplied, never calculated locally. These are display props only. Error and loading states hide prior details.

## Verification

- 55 of 55 automated tests passed, including eight new monitoring tests. Synthetic measurements exist only in tests.
- Chrome preview at 127.0.0.1 port 4184 passed 32 assertions with zero console errors and zero external HTTP requests. Development smoke test passed on port 5184.
- Administrator access succeeded. Hospital A, B and C had no monitoring link and each attempted in-app navigation redirected to /403.
- At 320, 375, 768, 1024, 1280 and 1440 px, no horizontal overflow was detected in the document or monitoring elements. The check compares scroll width with client width to exclude the scrollbar. Screenshots at 375 and 1440 px are outside Git.
- Verified linked refresh help, heading focus, keyboard disclosure and visible focus, reduced motion, Manrope and Inter. No physical device or screen reader testing.
- Vite 8.4.6 built 79 modules in 494 ms. CSS 39.42 kB (8.68 gzip), JS 317.58 kB (98.72 gzip).
- Source grew by 7,152 bytes and dist by 6,038 bytes. Before this report and Git publication the project used 62,237,898 bytes and frontend 61,722,723 bytes. Shared npm cache remained 926,692,515 bytes. Final Git and disk measurements accompany the publication receipt.

No new dependencies, backend changes, hardware probes, polling, credentials or persistence. Demo restrictions require future server authorization. G02, G03, genuine telemetry, authentication and M15 charts remain pending.
