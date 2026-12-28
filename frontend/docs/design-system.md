# Frontend design system

M13 Task 03 | Proposed shared rules for all [routes](routes.md)

## Color and typography

| Token | Value | Use |
| --- | --- | --- |
| Primary navy | #0F172A | Body text, headings, sidebar and high-contrast outlines |
| Primary blue | #2563EB | Primary buttons with white text, links and focus indicators on light surfaces |
| Healthcare teal | #0D9488 | Chart accents and decorative markers paired with navy labels |
| Background | #F8FAFC | Page canvas and alternating sections |
| Surface | #FFFFFF | Cards, tables, forms and text on navy |

Use navy on white for dense information. Avoid small white text on teal. Underline inline links. Pair status colors with text and a Lucide icon. Give chart series distinct markers or line styles. Check normal text contrast against a 4.5:1 target and controls against 3:1 during implementation.

Use system-ui with a sans-serif fallback. Set body text to 16 px with 1.5 line height, supporting labels to 14 px, section headings to 20 px and page titles to 24–30 px. Use tabular numerals for metrics. Keep units beside values and show the time zone for timestamps.

Use a 4 px spacing scale, 8 px control gaps, 16–24 px panel padding and 8 px corners. Prefer thin borders and clear headings. Keep primary actions visually distinct and limit each form to one submit action.

## Responsive layouts

| Width | Shell | Content |
| --- | --- | --- |
| Below 768 px | Compact header and keyboard-accessible navigation drawer | Single column, stacked filters, full-width form actions and 16 px gutters |
| 768–1023 px | Collapsible sidebar with visible role and scope | Two summary columns, full-width tables and charts |
| 1024 px and wider | Persistent 240 px sidebar and main header | Up to four summary columns, paired charts and 24 px gutters |

Public pages use a simple header and centered content. Limit the login form to 420 px. The administrator dashboard places platform health and site summaries above activity. The hospital dashboard leads with the site name and prediction action, followed by local participation and models. Preserve this reading order when stacking.

Keep tables in labelled horizontal scroll regions on narrow screens. Preserve column headings and identifiers. Resize charts to their container and move legends below when space is limited. Avoid page-wide horizontal scrolling. Review at 320, 768 and 1280 px and with browser zoom.

## Reusable patterns

- **AppShell and PageHeader** provide a skip link, one main heading, role, scope and active navigation. On route changes move focus to the heading. Escape closes the drawer and restores focus to its trigger.
- **DataSourceBanner** keeps a non-dismissible **Simulation Mode** label visible during scrolling, navigation and mobile use whenever mock or explicitly simulated data appears. Repeat it inside overlays that obscure the header. Label charts and results individually. Show **Source unconfirmed** for missing API provenance.
- **Prediction page** displays “Research only. Clinical validity has not been established.” above the form for all three tasks, including loading, empty and error states. Repeat it with each result.
- **Navigation** uses labelled landmarks, native links and buttons, and a programmatically identified current page. Support Tab and Shift+Tab in reading order, Enter on links and Enter or Space on buttons. Contain focus inside an open modal drawer. Keep visible focus rings clear of sticky headers. Focus the heading on the dedicated 403 and 404 screens and provide a keyboard-accessible recovery link.
- **MetricCard and DataTable** show a label, value, unit, scope and update time where available. Use “Unavailable” for missing values. Preserve genuine zeros. Label sort direction and pagination controls.
- **ChartFrame** includes a title, time window, units, legend, text summary and equivalent accessible data table. Use Recharts only where comparisons help. Compare compatible metrics and periods only. Never populate gaps with invented values.
- **PredictionForm** starts with a task selector. Render labelled fields and units only from approved contracts. Clear incompatible fields and stale results on task change. Associate inline errors with fields and focus the first invalid input. PredictionResult shows the task, model version, provenance and “Research only. Clinical validity has not been established.”
- **Buttons and fields** use visible labels, a clear keyboard focus ring and touch targets of at least 44 px. Decorative icons are hidden from assistive technology. Give icon-only controls accessible names. Respect reduced-motion preferences.

## Request and feedback states

| State | Behavior |
| --- | --- |
| Initial loading | Reserve panel space and announce loading politely. Do not show placeholder metric values. |
| Refreshing | Retain only same-scope, same-query content with a last-updated label. Clear stale content when scope changes. |
| Empty | Explain what is absent, such as no rounds yet or no matching audit events. Offer reset filters when relevant. |
| Submitting | Disable repeat submission and announce progress. Never retry prediction submissions automatically. |
| Invalid input | Preserve editable values in memory and give field-specific correction guidance. |
| Network or service error | Show a short safe explanation and retry for reads. Keep independent panels usable. Never fall back to mock data. |
| Access denied or expired | Remove protected information and follow the session rules in the route inventory. |

Use persistent inline feedback for failures. Announce urgent errors once. Keep passwords, patient inputs, raw responses and internal exception details out of feedback. See [architecture.md](architecture.md) for the service boundary.
