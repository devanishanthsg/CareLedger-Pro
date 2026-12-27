# M14 Task 07 · Model registry

Monish · Reviewer Nishanth · feature/m14-frontend-ui · Parent 2d7d5e07d00a29853a5d0321315a81a807addf16

From frontend run npm.cmd run dev -- --host 127.0.0.1 --port 5183 --strictPort. Open http://127.0.0.1:5183/login, select a workspace and follow Model registry.

## Interface boundaries

The existing /models route presents three planned studies from the shared prediction definitions. Case-insensitive search intersects with the category filter. The selected visible study controls the guidance and metadata. Clearing filters restores all studies. No inventory count is inferred from the disconnected service.

Administrator sees the planned global inventory with disabled management. Hospitals can switch between global releases for their site and their own local scope. Changing studies resets inventory scope. The UI is a demonstration. A future backend must authorize records before presentation.

Metadata labels are display conventions only. Version history defaults to disconnected. A future trusted caller can provide scoped display rows for filtering and comparison of up to two versions. Filtering clears the comparison. No model files, patient data, generated hashes, persistent storage or service calls were added. Download and verification are disabled. The SHA-256 explanation conveys the difference between file integrity and accuracy. M04–M06, M10, N12 and G03 remain pending or unconfirmed.

## Verification

- From frontend run node --test tests/*.test.js and npm.cmd run build. All 31 tests passed including six new registry tests. The registry renderer disables WebSockets to avoid conflicting with parallel tests. Vite 8.4.6 built 67 modules in 596ms. CSS 31.37 kB and JS 301.19 kB.
- Chrome loaded the development route and production preview on loopback ports 5184 and 4184. The preview run passed 72 assertions with no console errors or external HTTP requests. Tested search, no results, clear, study selection, metadata fallbacks, disabled controls, all workspace scopes and previous feature navigation.
- Each of the four workspaces passed 320, 375, 768, 1024, 1280 and 1440px width checks. Local Inter and Manrope loaded. Keyboard focus and reduced motion were verified. Solid white on forest is 14.51 to 1 and forest on sage is 11.88 to 1. Screenshots are outside Git. No physical device or screen reader tests.
- Only isolated stationery fixtures exercised populated history. Chrome displayed a captioned comparison with two row headers, disabled a third choice, and cleared selection on filtering. A 320-character identifier wrapped at 320px with document and client width both 305px. Loading and error states were tested through rendered markup.
- Logical bytes before and after build excluding this report and publication metadata were 62,095,585 to 62,118,955 for the project and 61,622,000 to 61,645,370 for frontend. Source grew by 11,569 bytes. Shared npm cache stayed at 926,692,515 bytes. No new dependencies, fonts or binary assets. Cost ₹0.
