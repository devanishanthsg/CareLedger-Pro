# M15 implementation roadmap

Monish owns implementation. Nishanth reviews. These are proposed work packages, not authorizations to begin development. Read the [architecture](visualization-architecture.md), [inventory](visualization-inventory.md) and [evidence rules](data-requirements.md) together.

| Order | Scope | Prerequisites | Acceptance and evidence |
| --- | --- | --- | --- |
| 01 · Planning | Four specifications, dependency and resource review | Verified M14 baseline | Resolve links, check inventory, run regressions and publish only documentation |
| 02 · Foundation | One shared accessible figure shell, table and feedback states, isolated tests | Review native-first renderer decision and M14 integration boundaries | Exercise missing versus zero, undefined, suppressed, failed and stale inputs. No chart library or production fixtures |
| 03 · Comparison validation | Pure display validation and compatible grouping | Agreed study and metric semantics with M11 and M12 | Reject mismatched scopes, definitions, scales and split IDs. Preserve distinct partition and method labels |
| 04 · Evaluation | ML1–ML7, starting with one metric and a count matrix | M10 versions, M11 matched runs, M12 evaluation | Confirm per-class denominators, confusion orientation and method scopes. Screen and table agree |
| 05 · Federated studies | FL1–FL6, round provenance and controlled partitions | M09 aggregation, M10 checkpoints, M11 experiments, M12 scores | Missing rounds break lines, no inferred participation, approved weighting and byte boundaries |
| 06 · Ledger overhead | BC1–BC3 and BC5 | Relevant N09–N15 owners, M10 artifact references | Verify finality, timing windows, storage boundaries and inaccessible evidence handling |
| 07 · Resource evaluation | RE1 and RE2 | M11 profiling protocol and approved backend instrumentation | Separate measured values from planning limits and display coverage |
| 08 · Optional review | ML8, BC4 and RE3 only with evidence and time | Core views verified and owner approval | Document integration rule, proof workload and storage scope. Defer BC6 and RE4 until justified |
| 09 · Final verification | Cross-workspace, accessibility, build and handoff | All included views reviewed against G03 and G07 | Confirm authorized scopes, data parity, regression counts, resource deltas, Git publication and peer checklist |

## Release gates

- M14 is under peer review. No assumed approval for G02, G03, G07, M09–M12 or N09–N15. Agree provisional ownership before scheduling. A missing producer leaves the corresponding visualization unavailable.
- Use isolated nonclinical tests only until genuine evidence is authorized. Production integration requires G03, server-side access checks and approved data minimization. Research claims require G07. Keep read-only disconnected states whenever these gates are unmet.
- Native HTML, CSS and SVG are the recommended starting point. A proposed Recharts change requires explicit approval of a pinned version, compatible peers, lockfile, license review and measured installation and output impact. No paid tooling or remote runtime assets.
- For each implementation task rerun the [frontend checks](../../README.md), verify all four workspaces, keyboard alternatives, 200% zoom, reduced motion and 320, 375, 768, 1024, 1280 and 1440 px layouts. Compare plotted values with accessible rows and verify no cross-site exposure through tooltips, history or stale state.
- Record before and after project, frontend, Git, build and incremental cache bytes. Stay within ₹0, 700 MB frontend, 3 GB project target, 4 GB hard limit and 1 GB free buffer. Stage task files only, review the diff, publish successful work to the designated feature branch and verify matching hashes and clean status. Preserve M14 history. No automatic merges.
