# M14 · Page interface specifications

## Navigation contract

Follow routeConfig, canPreview and DemoWorkspaceContext. Every path below is existing. Section links stay on the landing page. Shared pages derive scope from the selected workspace. Keep browser titles, skip link, one main heading, route-change focus and scroll reset.

### Public journey

1. **Home `/`** · CareLedger-Pro wordmark links home. Research, How it works and FAQ are section links. Keep Demo workspaces visible. Collapse links into the existing keyboard menu on small screens. Keep Simulation Mode visible.
2. **Hero** · Left column reads “How can three hospitals learn together?” Follow with one sentence introducing a simulated research platform. Launch workspace leads to `/login`. A secondary anchor jumps to methodology. On the right, frame an original healthcare network illustration in sage. On mobile place it below the actions.
3. **Research capabilities** · Three equal cards pair an original pictogram with a question about diabetes prediction, heart disease prediction or 30-day hospital readmission prediction. Label each Planned. Explain the research objective without scores, promises or a direct link into restricted pages.
4. **Federated learning** · Pair a diagram of Hospital A, Hospital B and Hospital C with a numbered explanation of the intended cycle. Local training produces updates, aggregation combines them and a shared model returns for evaluation. Provide a matching text list. Label this conceptual, with no claim of privacy guarantees or active training.
5. **Blockchain auditing** · Show a model update alongside a linked ledger reference. Explain the goal of tracing changes. Separate auditability from evidence of model quality. No real hashes or verification badges.
6. **Methodology** · Describe planned task definition, simulation across sites, model comparison and review of provenance in reading order. Mark dataset, evaluation criteria and findings pending approval.
7. **FAQ** · Native disclosures explain whether hospitals are real (simulated), whether the demo diagnoses (no) and what refresh retains (workspace clears). Use descriptive summaries and visible focus.
8. **Close** · Forest band repeats Launch workspace. Footer offers home, methodology and demo links with “Research and education only. Not for clinical use.” No endorsements, invented partners or testimonials.

### Selection and recovery

- **Demo selector `/login`** · Start with “Choose a demo workspace” and explain that no sign-in takes place. Four labelled actions in a two-by-two grid stack on mobile. Administrator opens `/admin`. Hospital A, Hospital B and Hospital C each open `/hospital` with the chosen label. Explain scope before each action. Avoid password inputs. Workspace selection lives in React memory only.
- Without selection, restricted visits and refresh of a protected route return to the selector. A mismatched role goes to `/403` with guidance to choose an allowed workspace. Unknown URLs resolve to `/404` with a home link. Keep both recovery pages public. Never echo arbitrary paths or private details.

### Shared dashboard wireframe

Topbar with menu control, workspace link and Exit demo → persistent Simulation Mode banner → role-filtered sidebar beside breadcrumbs, page heading and content → research disclaimer. Exit clears context and returns home. Workspace link reopens selection. On scope change discard old details, filters and pending views.

Use the existing compact desktop toggle and mark the current link with aria-current and a sage highlight. Below 64rem use the labelled modal drawer, Tab and Shift+Tab containment, Escape, close control and focus restoration. Close on route changes and transfer focus to the desktop toggle on expansion. Breadcrumbs link to the role overview and identify the current page. Let the topbar wrap instead of hiding scope.

- **Administrator overview** · Participation across three simulated sites first, then planned prediction topics and training overview alongside unavailable model and ledger status. Provide seven permitted feature shortcuts. No hospital prediction action.
- **Hospital overview** · Put the selected site name in the heading. Hospital A sees A context only, B sees B only and C sees C only. Pair planned tasks with local training and available model summaries. Offer four permitted feature links. No site switcher inside data panels or administrator links.
- Use dashboard cards for summaries and captioned tables for comparisons. Stack panels below 48rem. Preserve [shared feedback and table behavior](visual-design-specification.md). Empty states are the default for disconnected services. Loading and error designs below apply only to future genuine requests or explicitly labelled UI demonstrations.

## Eight feature views

All are proposed replacements for placeholders inside the current shell. Controls below describe local presentation only. Never simulate a successful operation. Demo guards guide navigation and provide no authentication, RBAC or hospital data isolation. Future FastAPI integration needs approved G02/G03 contracts and server authorization before data reaches the browser. Never persist sensitive values or expose raw records.

### 1. Hospital management · `/admin/hospitals` · Administrator

Review simulated participation. Place a site filter above a hospital table and read-only detail panel. Selecting a site expands its context in place. On phones use an inline disclosure beneath the row. Give each toggle a site-specific name and expanded state.

Loading reserves the table header. Empty reads “No participation information connected.” On error keep site choices and offer retry. No enrollment, editing or contact details. Requires approved site directory, participation definitions and administrator permissions.

### 2. Healthcare prediction · `/hospital/prediction` · Hospital A, B or C

Explore the three planned tasks. Use a labelled radio group above a task description and unavailable input and result regions. Selection changes guidance only. Stack regions on narrow screens and announce the new task politely.

Loading describes task guidance only. Empty reads “Prediction unavailable.” On error remove stale guidance and offer reselection. No patient entry, submission, score or diagnosis. All prediction inputs remain provisional until dataset and model contracts, validation, output interpretation and site authorization are approved.

### 3. Federated learning · `/learning` · All four workspaces

Explain participation over rounds. Put a scope label and static network key above a round list and detail disclosure. Selecting a round reveals permitted participation only. On mobile use a vertical sequence with a text equivalent for the graphic.

Loading announces round retrieval. Empty reads “No rounds connected.” On error replace the timeline with retry. Administrator may review cross-site participation. Hospitals see only their own activity. No training controls or update contents. Requires approved round lifecycle, visibility and aggregation descriptions.

### 4. Model registry · `/models` · All four workspaces

Review model versions. Arrange a task filter, version list and comparison table. Allow selection of up to two visible versions and a clear action. Stack labelled detail groups on phones. Announce selection count and associate headers with values.

Loading reserves the list. Empty reads “No versions available in this workspace.” On error clear comparison and offer reload. Administrator sees permitted registry entries, hospitals only versions released to their site. No downloads or deployment. Requires approved version metadata, comparability rules and release permissions.

### 5. Blockchain explorer · `/admin/blockchain` · Administrator

Trace links between model changes and audit references. Show a reference list, verification legend and expandable provenance panel. Select an entry to inspect its relationship. Wrap monospace identifiers on mobile and pair every status icon with text.

Loading announces reference lookup. Empty reads “Ledger disconnected.” On error display “Verification unavailable” and retry, never infer failure or success of a ledger check. No signing, keys, writes or raw payloads. Requires authorized reference mapping and verification semantics.

### 6. Research analytics · `/analytics` · All four workspaces

Examine approved aggregates. Place task selection before a comparison figure and equivalent captioned table. Let readers alternate views without losing selection. On phones prioritize the table in a named scroll region. Provide a text summary and distinguish series with labels and shapes.

Loading reserves figure space. Empty reads “No approved aggregates.” On error remove stale comparisons and allow retry. Administrator may compare permitted sites. Hospitals get local aggregates only. No individual drill-down. Requires approved measure definitions, comparable cohorts, disclosure controls and scope.

### 7. System monitoring · `/admin/monitoring` · Administrator

Review service availability and freshness. Show a summary strip above a service list with a manual refresh action. On phones stack service cards with timestamp labels. Keep focus on refresh and announce completion once.

Loading marks the list busy and prevents duplicate refresh. Empty reads “Monitoring disconnected.” On error show unknown availability and retry, never a green default. No host details, diagnostic dumps or service controls. Requires approved health summaries, freshness rules and access checks.

### 8. Audit logs · `/admin/audit` · Administrator

Inspect redacted activity. Place period and type filters above a captioned event table with expandable summaries. Apply or clear filters explicitly. Stack controls on phones and keep detail adjacent to its trigger. Announce result changes and associate any range errors with controls.

Loading keeps filter labels visible. Empty distinguishes disconnected logs from no matches and allows clearing filters for the latter. On error hide details and offer retry. No exports, identifiers of individuals or unredacted payloads. Requires server-side redaction, event taxonomy, time conventions and authorized retrieval.
