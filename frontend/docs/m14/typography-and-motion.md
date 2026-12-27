# M14 · Reading and motion

## Local type proposal

Use Manrope for the wordmark and headings, Inter for prose, tables, controls and navigation. Fall back to system-ui and sans-serif immediately. Use Inter with tabular numerals for aligned metrics and ui-monospace, Consolas, monospace for identifiers. Allow long strings to wrap. These are CareLedger choices.

Later, after asset approval, verify upstream family versions and redistribution terms. Retain copyright and license notices beside each locally hosted WOFF2 and record source, version and any permitted subsetting. Prefer one upright variable file per family, each below 145 KB and combined below 300 KB measured on disk. Check required glyph coverage, including punctuation and ₹. Use font-display swap, reserve line height, compare fallback wrapping and avoid remote font requests. Keep system fonts if rights, size or legibility checks fail. No fonts supplied here.

| Role | Proposed size at 16px root | Desktop target | Weight / line height |
|---|---|---|---|
| Hero | clamp(2.25rem, 1rem + 4.7vw, 5rem) | 64–80px | 700 / 1.06 |
| Section | clamp(1.75rem, 1rem + 2.35vw, 3rem) | 40–48px | 700 / 1.15 |
| Page | clamp(1.5rem, 1rem + 1.2vw, 2.25rem) | 28–36px | 700 / 1.2 |
| Card | clamp(1.125rem, 1rem + .4vw, 1.5rem) | 20–24px | 600 / 1.3 |
| Body | .9375–1rem | 15–16px | 400 / 1.55 |
| Button | .875–1rem | 14–16px | 600 / 1.4 |
| Supporting label | .75–.875rem | 12–14px | 600 / 1.5 |

Use modest negative tracking on display text only. Keep prose near 60 characters per line. Never truncate a warning or force a heading break. Verify zoom and fallback fonts with the longest task title.

## Optional motion

Start with the final visible state. Enable effects only under prefers-reduced-motion: no-preference. Use plain CSS ease-out and native JavaScript for visibility detection where needed. No new runtime.

| Trigger | Treatment | Safeguard |
|---|---|---|
| First section entry | Rise 8px and fade from 85% over 240ms once | IntersectionObserver disconnects after entry. Skip on missing support or focus |
| Actionable card hover | Lift 2px over 150ms on fine pointers | Maintain static focus ring and touch affordance |
| CTA hover | Decorative arrow moves 4px forward over 150ms | Label and hit area stay fixed |
| FAQ disclosure | Fade answer in and rotate chevron over 160ms | Native disclosure state changes immediately, close without delay |
| Navigation opens | Translate drawer 8px and fade in over 180ms | No delayed focus, route change or Escape |
| Network enters view | Three markers travel once toward the shared model over 600ms with 60ms offsets | Keep paths, labels and caption static. Illustrative only |

For prefers-reduced-motion: reduce, remove movement, fades, spinning and smooth scrolling. Show the static diagram and textual loading status. Respond to preference changes during playback. Never replay on every scroll. Avoid background videos, heavy 3D, scroll hijacking and continuous effects.

Acceptance exercise for later work: tab through the page before reveals, toggle FAQ with keyboard, close navigation mid-transition, resize through 64rem and repeat with reduced motion and blocked fonts. Reading order, focus, geometry and information must survive.
