# M14 Task 02 · Public landing page

Monish · Review by Nishanth · Baseline bbf5d429395da5ff5b37fd91737e9b26aeac3e48 on feature/m14-frontend-ui.

## Scope

The home route uses a dedicated header and footer within PublicLayout. The mobile disclosure supports Escape and focus return. Launch Workspace opens the existing demo selector. Explore Research and section links navigate within the page. The three research cards point to the planned comparison methodology. The FAQ and footer explain simulation, privacy limitations and research-only use. No predictions, training, ledger operations or authentication are implemented.

Responsive Manrope headings and Inter body text use local variable faces, swap and system fallback. Calculated opaque sRGB contrast ratios on off-white are 13.47 for forest, 6.91 for the softer heading accent and 7.04 for body text. White on forest is 14.51. Teal is decorative. Motion uses 240ms entrances, 150ms card and arrow transitions, 160ms disclosure entry, 180ms mobile menu and one 600ms network reveal. Effects require no-preference. Content starts visible.

## Provenance

Google Fonts CSS supplied the upright Latin WOFF2 files. Keep each copyright and SIL Open Font License 1.1 notice in src/assets/fonts with its font when redistributing. No external runtime font service is used.

- [Inter 400–700](https://fonts.gstatic.com/s/inter/v21/UcC73FwrK3iLTeHuS_nVMrMxCp50SjIa1ZL7.woff2) · 48,368 bytes · [original notice](https://github.com/google/fonts/blob/main/ofl/inter/OFL.txt) · inter-OFL.txt
- [Manrope 600–800](https://fonts.gstatic.com/s/manrope/v23/xn7gYHE41ni1AdIRggexSg.woff2) · 24,532 bytes · [original notice](https://github.com/google/fonts/blob/main/ofl/manrope/OFL.txt) · manrope-OFL.txt

Original project artwork includes the geometric helix, four-part brand mark, favicon and inline research pictograms. HospitalNetwork is reused from M13. The two standalone SVGs total 52,180 bytes. XML checks found no scripts, event attributes, external links or embedded foreign objects. No third-party illustration or Framer code is included.

## Reproduction and evidence

From frontend, run node --test tests/architecture.test.js and npm.cmd run build. Start npm.cmd run dev -- --host 127.0.0.1 --port 5183 --strictPort and open http://127.0.0.1:5183/ or use npm.cmd run preview -- --host 127.0.0.1 --port 4183 --strictPort after building.

- Nine existing tests passed with zero failures or skips. Vite 8.4.6 transformed 48 modules in 590ms. Production CSS was 16.47 kB and JS 278.44 kB.
- Headless Chrome rendered development and preview through Vite's local servers. Both local font files and the helix returned HTTP 200 on each server. Both faces reported loaded in preview. No console errors remained after adding a local favicon.
- At 320, 375, 768, 1024, 1280 and 1440px the document scroll width equalled its client width (305, 360, 753, 1009, 1265 and 1425px respectively with Chrome's scrollbar). Desktop and mobile screenshots were captured separately from the repository.
- Browser checks exercised both CTA destinations, all four header and footer anchors, mobile menu and Escape, keyboard focus and FAQ open/close, three cards, planned learning and auditing, comparison steps, disclaimer and all four demo selections. Reduced-motion emulation confirmed no animations or timed transitions on sampled elements. Testing covered Chrome and did not include a screen reader or physical phones.
- Before implementation the project occupied 61,561,393 bytes, frontend 61,254,446, source 42,709 and dist 286,880. After the build, before this report and Git publication, totals were 61,838,271, 61,531,324, 185,897 and 420,497 bytes respectively. Shared npm cache remained 926,749,008 bytes. No additional dependencies or backend changes.

G02, G03 and M13 peer approval remain unconfirmed. Dashboard refinement is outside Task 02.
