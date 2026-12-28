# Frontend initialization checklist

M13 Task 03 | Owner Monish | Peer reviewer Nishanth

Future steps only. No commands below have been run for Task 03. Leave each item open until evidence is recorded. Use PowerShell from D:\CareLedger-Pro\frontend unless stated otherwise.

## Release gates

- [ ] Record Monish's decision and Nishanth's review of the [architecture](architecture.md), [design system](design-system.md) and [routes](routes.md), including role permissions and site boundaries.
- [ ] Confirm G01 remains approved. Wait for G02 architecture (in progress), G03 communication, authentication and session contracts (pending), and G04 shared GitHub repository setup (pending). Tasks 01 and 02 are complete.
- [ ] After G04, run `git rev-parse --show-toplevel` and `git status --short`. Expect D:\CareLedger-Pro as the shared root. Confirm the agreed branch, tracked README and docs, and exclusions for node_modules, dist and local secrets. Never initialize a nested repository. Stop on conflicts or unprotected existing work.
- [ ] Record a clean baseline commit with `git rev-parse HEAD`, file inventory, README and docs hashes, and storage readings. Agree on the file list and rollback plan before making changes.

## Compatibility and approval

- [ ] Check `node --version` and `npm --version`. Select a supported Node.js LTS release compatible with the chosen Vite and npm versions. Compare their published engine requirements and check React and React DOM matching versions. Record exact versions and verify peer requirements. Stop on missing tools or mismatches and request approval before changing the toolchain.
- [ ] Obtain explicit approval for initialization, package versions, network downloads, installation and expected disk use. Initial runtime packages are react and react-dom. The initial development dependency is vite. Native Fetch requires no package. Defer Tailwind CSS, React Router, Recharts and Lucide React until needed and approved for installation. Any additional plugin, scaffold dependency or library requires separate approval.

## Storage checks

- [ ] Before setup, after installation and after building, measure frontend and project bytes separately. From frontend run `Get-ChildItem -LiteralPath . -File -Recurse -Force | Measure-Object Length -Sum` and repeat with `-LiteralPath ..` for the project. Do not add these overlapping totals. Include hidden files, installed packages and build output.
- [ ] Locate npm's cache with `npm config get cache`. Measure its growth separately if external and count attributable growth once. Check available bytes on affected drives with `Get-PSDrive -PSProvider FileSystem`. Record baseline, projected peak and actual deltas. Stop if measurements fail or projected temporary files could breach limits.
- [ ] Keep frontend within 700 MB, target 3 GB overall, never exceed 4 GB overall and retain at least 1 GB free on each affected drive. Budget is ₹0.

## Proposed initialization after approval

- [ ] Confirm the working directory with `Get-Location`. Preserve README.md and docs/ in place. Stop if any proposed new file already exists. Use manual Vite setup to avoid scaffold replacements in this populated directory.
- [ ] Run `npm init -y` only in frontend. Review package.json, mark it private, use ES modules and define dev, build and preview scripts invoking `vite`, `vite build` and `vite preview` respectively.
- [ ] Substitute approved exact versions for the placeholders before running `npm install --save-exact react@<version> react-dom@<version>` and `npm install --save-dev --save-exact vite@<version>`. Review package.json and package-lock.json against the approval list.
- [ ] Add only the approved index.html and src/main.jsx entry files. Mount a minimal React root with a neutral heading. Use the React import required for classic JSX. Leave application features, data and authentication out of this smoke test.

## Verification and recovery

- [ ] Run `npm run dev -- --host 127.0.0.1`. Open the printed local URL, verify the heading, refresh and check for console or network errors. Stop with Ctrl+C.
- [ ] Run `npm run build`. Require a successful exit and inspect dist/index.html and generated assets. Check for unexpected fixtures, credentials or preview controls. Run `npm run preview -- --host 127.0.0.1`, verify the built page and assets locally, then stop with Ctrl+C.
- [ ] Repeat storage measurements, compare hashes and inspect `git status --short`. Record results and any deviations before requesting review.
- [ ] On failure, stop running servers and capture sanitized errors. Compare current paths with the baseline. Remove only confirmed new setup artifacts from this attempt after checking their absolute paths and ownership. Restore any affected tracked files individually from the recorded baseline only after protecting intervening edits. Preserve README.md, docs/, unrelated work and shared caches. Avoid blanket resets or cleanup. If ownership is unclear, pause for review.
- [ ] Verify hashes, Git status and storage again. Document remaining differences and resolve the failure before retrying.
