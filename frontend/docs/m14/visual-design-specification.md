# M14 · CareLedger-Pro visual design

Monish · Task 01 proposal for Nishanth’s review · Applies to the M13 prototype.

## What the reference shows

The [Medefy services page](https://medefy.framer.website/service) at desktop width showed a left wordmark, centered navigation and a dark pill action on the right. A large, tightly spaced, bold two-line sans heading sat above lighter centered copy. Wide vertical gaps separated the header, introduction and image group. One tall green anatomical image sat beside shorter rounded tiles with circular icon treatments. A floating promotion obscured some content. The still view establishes neither motion behavior nor exact fonts, spacing or mobile behavior.

## CareLedger direction

Give the public page room to explain a research question. Lead with a left-aligned headline and a three-site diagram on the right. Carry a single fine line from the network motif into section markers. Alternate open canvas and sage bands, reserving a solid forest block for the final invitation. Avoid promotional overlays, copied template content and medical sales language. Inside the workspace, prioritize scanning, scope and keyboard use over decorative imagery.

Keep React, JavaScript/JSX, Vite, React Router DOM, plain CSS custom properties, feature folders, shared components and tests. Extend existing tokens in a later approved task. Keep PublicLayout and the two role wrappers around DashboardLayout. See [interfaces](page-interface-specifications.md), [type and motion](typography-and-motion.md), [art direction](visual-asset-plan.md) and [delivery gates](implementation-roadmap.md).

## Color decisions

Ratios calculated from linearized sRGB relative luminance using (lighter + 0.05) / (darker + 0.05), rounded to two decimals. Target 4.5 to 1 for normal text and 3 to 1 for large text and meaningful graphic boundaries. Values assume opaque solids.

| Token and foreground | Background | Ratio | Use |
|---|---|---:|---|
| Deep forest --forest #102E2B | White --surface #FFFFFF | 14.51 | Headings, underlined links, inverted primary action |
| Deep forest #102E2B | Off-white --background #F5F7F5 | 13.47 | Public text |
| Deep forest #102E2B | Soft sage --sage #E1EBE4 | 11.88 | Selected item and simulation label |
| Midnight navy --navy #0F172A | White #FFFFFF | 17.85 | Body, data and focus outline |
| Medical teal --teal #0D9488 | White / off-white | 3.74 / 3.48 | Diagram strokes only, fails normal text in either direction |
| --control-line #64748B | White | 4.76 | Field outlines |
| --success #115E59 | #CCFBF1 | 6.73 | Completed |
| --warning #854D0E | #FEF3C7 | 6.15 | Needs review |
| --error #991B1B | #FEE2E2 | 6.80 | Failed |
| --info #1E40AF | #DBEAFE | 7.15 | Planned |

Keep M13 semantic backgrounds and add plain text plus distinct symbols. Never use color alone. Use a 3px navy outline with 3px clearance on light surfaces and white on forest. Keep focus unobscured. Retest hover, selected, focus and forced colors in the browser before release.

## Layout and components

- Reuse Container at 70rem maximum. Use the 4, 8, 12, 16, 24, 32 and 48px spacing scale. Public sections get 48–96px vertical padding with 16–48px gutters. Workspace panels use 16–24px padding and 16px gaps.
- Below 48rem, stack copy before diagrams and use single-column forms. From 48rem, pair cards. From 64rem, use a 7/5 hero split, three capability columns and the persistent workspace rail. Let the available panel width override column counts. Test at 320, 768, 1024 and 1440px and with 200% text zoom.
- Card uses a white surface, 16px radius, quiet 1px divider and existing shadow. Illustration frames use 24px corners. Only interactive cards elevate. Give each one a single named link without nested controls.
- Use links for destinations and buttons for actions. Public pills use 999px radius, dashboard controls 10px and all touch targets at least 44px square. Primary uses white on forest, hover white on navy, secondary forest outline on white. Keep labels stable during pending actions. Explain unavailable controls beside them.
- Forms use visible labels, 16px input text, help before entry and linked errors beneath. Group choices with a legend. On submission failure focus an error summary linked to fields. Keep safe choices available for correction.
- Tables use captions, scoped headers, left-aligned labels and right-aligned tabular values. Indicate sort direction programmatically. Keep row context on small screens with a named keyboard-scrollable table region. Wrap identifiers and avoid page-level overflow.
- Reuse feedback components. Mark busy regions and announce loading once. Reserve space without shimmering. Distinguish disconnected, empty and filtered-out views. Offer clear filters only for the latter. Announce errors once with safe recovery and no server details. Keep unavailable values explicit, never substitute zero.
