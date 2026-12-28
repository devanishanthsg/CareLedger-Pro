# CareLedger-Pro frontend architecture

M13 Task 03 | Owner Monish | Peer reviewer Nishanth | Awaiting review

Task 02 documentation is complete. Follow the [initialization checklist](initialization-checklist.md) only after its approval gates are met.

CareLedger-Pro studies diabetes, heart disease and 30-day hospital readmission prediction across three simulated hospitals. The interface should let administrators inspect collaboration across sites and hospital users work within their own site. All prediction output is for research only. Clinical validity has not been established.

G01 is approved and M13 Task 01 is complete. G02 architecture is in progress. G03 communication contracts and G04 repository setup are pending. This document proposes a design. Implementation waits for G01–G04 completion and review by Monish and Nishanth.

## Technology and cost

| Baseline | Responsibility |
| --- | --- |
| React and JavaScript | Compose pages from small components and hooks |
| Vite | Local development and production build |
| Tailwind CSS | Apply shared tokens and responsive utilities |
| React Router | Match paths, nest layouts and handle navigation |
| Recharts | Render aggregate visualizations with equivalent tables |
| Lucide React | Import only the icons used |
| Native Fetch API | Exchange REST JSON with Python FastAPI |

Use system fonts and built-in browser and React features. No extra packages or paid services are proposed. Review any addition and its disk impact before adoption. Keep the frontend including dependencies, caches and builds within 700 MB. Target 3 GB overall, stop before exceeding 4 GB or reducing free space below 1 GB. Avoid local dataset copies and accumulated builds. Budget is ₹0.

## Proposed source tree

Only docs and the existing README belong to this planning task. Future paths below are relative to frontend/.

```text
src/
  app/             router, session provider and service selection
  layouts/         PublicLayout, AdminLayout, HospitalLayout
  pages/           one route entry per page in routes.md
  features/
    hospitals/     site directory and site summaries
    learning/      rounds and participation
    prediction/    task selector, input form and result
    models/        model versions and metadata
    blockchain/    audit reference lookup
    analytics/     metric filters and comparisons
    monitoring/    service status
    audit/         event history
  components/
    navigation/    header, sidebar, mobile drawer
    data/          tables, metric summaries, chart frames
    feedback/      loading, empty, error and access states
    forms/         labelled fields, validation summaries
  services/
    contracts/     view data definitions and response checks
    api/           Fetch client and domain adapters
    mock/          simulated adapters and synthetic fixtures
  hooks/           shared request lifecycle
  styles/          tokens and base styles
```

## Component hierarchy and data ownership

- App provides the selected services and session context to Router.
  - PublicLayout renders the public header and landing or login page.
  - SessionGuard resolves identity before RoleGuard checks the route policy.
    - AdminLayout shows platform navigation and an explicit scope indicator.
    - HospitalLayout shows the authenticated site and its allowed navigation. No site switcher.
    - Both compose AppShell with Header, Sidebar or MobileDrawer, Main and a route outlet.
      - PageHeader and DataSourceBanner precede feature panels.
      - Each panel uses a RequestState wrapper around a form, table, chart or summary.

Keep the session status, authorized role and site scope in context. Derive navigation from the [route inventory](routes.md). Store non-sensitive filters and pagination in the URL when useful for navigation. Keep drawer state, transient form values and validation local. Use a reducer for prediction submission states if needed. Derive summaries from the current response. Avoid a global data store.

A request hook owns loading, success, empty and failure states for each panel. Abort obsolete reads on filter change or unmount and ignore late responses. Clear scoped data on logout, role or site change, and when switching data sources. Reset prediction output when the task or inputs change. Keep inputs in memory only and discard them on exit. Never include sensitive values in URLs, logs, analytics or persistent browser storage.

## Service boundary

Pages call domain operations through one injected interface. Only the API adapter knows HTTP paths. Only the mock adapter imports fixtures. Neither pages nor shared components import fixtures or call Fetch directly.

| Proposed operation | Inputs | Data consumed by the UI |
| --- | --- | --- |
| Resolve session | G03 authentication mechanism | signed-out status or role and permitted scope |
| List hospitals | page and filter | authorized site summaries |
| Read learning rounds | round filter | participation and round status |
| Request prediction | task and approved input fields | output, model version and provenance |
| List models | task filter | versions and published metadata |
| Read blockchain references | approved reference filter | reference and reported verification status |
| Read analytics | task, period and permitted scope | aggregate metrics with units and source |
| Read monitoring or audit history | time range and page | service health or redacted events |

Dashboards compose these reads within the authorized scope. These are UI needs, not agreed endpoint names or schemas. Missing metadata stays unavailable. Never infer blockchain verification from the presence of a reference.

### Simulated mode

Select one adapter explicitly at startup. An unknown mode blocks data access. Development fixtures use fictional site labels, aggregate summaries and scenario states for three simulated sites. Use no raw patient records, credentials, real identities or fabricated performance results. Simulate prediction form states without claiming a measured outcome. A mock role preview is confined to development. Exclude fixtures and preview controls from the production build.

Keep **Simulation Mode** visible whenever mock or explicitly simulated data appears, including simulated FastAPI responses. Label each chart and result by provenance. Use **Source unconfirmed** for missing API provenance and withhold interpretation. Never substitute mock content for a failed API request.

Development mock adapters must never contact protected endpoints. Label mock authentication **Role preview only — no authenticated session**. It grants no genuine access. Production uses only API adapters and cannot enable mocks through browser settings or query parameters.

Never hardcode credentials. Keep patient records, passwords and authentication secrets out of frontend fixtures and browser storage, including localStorage, sessionStorage, IndexedDB and browser caches. Authentication and session contracts remain pending G03.

### API mode and future integration

1. Align the page boundaries and permitted actions with G02. With G03, agree on the base URL, methods, paths, JSON fields, units, pagination, error format, provenance, authentication, session expiry and site enforcement. Authentication integration remains pending G03.
2. Configure only public connection settings in the client. Keep secrets and privileged credentials out of source, builds and fixtures. Follow the approved session mechanism. The backend must authorize every operation and enforce site isolation independently of navigation and guards.
3. Implement one Fetch client for JSON headers, cancellation, status checks and safe error mapping. Validate responses at the adapter boundary before mapping them to view data. Distinguish a valid empty result from a malformed response. Never render raw server errors.
4. Implement each adapter against the agreed contract. Check both adapters against the same view expectations using synthetic inputs. Test expired sessions, forbidden access, wrong-site requests, unavailable services, malformed JSON and interrupted requests.
5. Exercise API mode against an approved test backend. Confirm that provenance survives mapping, role changes clear prior data, and failed requests never display simulated results. Verify production output excludes mocks before release.

See [design-system.md](design-system.md) for presentation and [routes.md](routes.md) for role-specific behavior.
