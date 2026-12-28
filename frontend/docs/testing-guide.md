# M13 regression guide

Use the [README](../README.md) for setup. Run from frontend on an existing verified install. Use a clean branch and capture the revision, browser, viewport, expected and observed outcomes. Do not enter credentials or patient information.

## Repeatable checks

```powershell
git status -sb
node --version
npm.cmd --version
npm.cmd ls --all
npm.cmd audit
node --test tests/architecture.test.js
npm.cmd run build
Get-ChildItem dist -Recurse -File
git check-ignore node_modules/ dist/ .env
```

The audit contacts the npm registry. Report any access failure separately and do not run automatic fixes. The nine Node tests use the built-in runner and check route documentation, metadata, role menus, direct version pins and simple static import reachability. The import scanner covers current relative JS, JSX and CSS syntax, not dynamic imports or individual unused exports. The tests do not drive a browser.

## Browser checks

Run development and preview on loopback in separate terminals. Use the exact URLs printed by Vite. Inspect the console and resource origins. For production, hard-load /admin/audit, /hospital/prediction and /analytics without a selection. Expect the HTML shell followed by /login. Unknown URLs must settle on /404. Verify the landing page, 403 and 404 recovery links.

1. Use Tab and Enter on Skip to content and confirm main receives visible focus. Open all three Learn more panels with Enter and close with Space. Check the hospital diagram alternative, headings, landmarks and labelled controls.
2. Choose each demo. Compare sidebar labels to [routes](routes.md). Open every link. Check location, title, focused h1, one current sidebar item, breadcrumb and role-specific copy. Verify Back, Forward and breadcrumb overview recovery.
3. From administrator audit, select the topbar workspace label, choose Hospital A, then go Back twice. Expect /403. Recover via Workspace overview. Repeat from hospital prediction into Administrator. Switch B to C and inspect all visible site references. Reload a dashboard. Expect /login. Exit from a feature and press Back. No previous role should return.
4. Test the matrix in the [report](m13-verification-report.md) at 320, 375, 768, 1024, 1280 and 1440 CSS pixels. Compare document scrollWidth and clientWidth, inspect wrapping and cards, and check only one type of menu trigger is visible. Collapse and expand at desktop widths. Inspect link names with labels hidden.
5. Below 1024 px open Menu by keyboard. Check the modal name, Close menu focus, Shift+Tab to last link, Tab back to first, inert background, Escape and button dismissal with focus restoration. Select a route and expect drawer closure and heading focus. Resize an open drawer to desktop and check focus on the sidebar toggle.
6. For standalone controls, use a temporary untracked Vite entry with React createRoot and the named exports in components/ui/Controls.jsx, components/feedback/States.jsx and components/common/Site.jsx plus Container.jsx. Import src/index.css. Render the variants listed in the report. Attach counters to disabled actions and retry. Check click, focus, hash, label association, described-by IDs and native disabled flags. Remove the entry before building or staging.
7. Check computed foreground/background colors. Linearize each sRGB channel using c/12.92 for c ≤ 0.04045 and ((c+0.055)/1.055)^2.4 otherwise. Weight by 0.2126, 0.7152 and 0.0722. Compare (lighter + .05)/(darker + .05) against 4.5 for normal text and 3 for large text and meaningful boundaries. Check the actual reduced-motion preference where supported and record CSS-only checks separately.

## Resource and release checks

Measure file bytes with Get-ChildItem -Force -Recurse -File piped to Measure-Object Length -Sum for src, tests, docs, node_modules, dist, the frontend, .git, the root and the Windows npm cache. Count nested totals only once. Compare before and after. Check drive space with Get-PSDrive. Review git diff and staged names, exclude generated or private content and compare git rev-parse HEAD with git ls-remote origin refs/heads/feature/m13-frontend-init after publishing. Record publication evidence outside the commit being measured.
