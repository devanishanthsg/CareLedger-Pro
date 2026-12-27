# Evidence and data requirements

Provisional display semantics for the [inventory](visualization-inventory.md). This document defines no endpoint, serialized payload, storage schema, approved clinical label or threshold. Monish and Nishanth should confirm meanings with the relevant owners before G03 integration.

## Observation identity

| Group | Minimum evidence | If absent |
| --- | --- | --- |
| Provenance | Authorized source, study, experiment and run reference, model version, seed, method, recorded time, validation status | No attribution or comparison without applicable identifiers |
| Evaluation | Dataset version, split identifier, evaluation population and scope, positive class definition, preprocessing, sampling, threshold rule and metric definition | Withhold affected comparison |
| Training | Local-only, centralized or federated method, optimizer and training configuration, version lineage, partition strategy, round and aggregation rule where applicable | No inference from chart position or filename |
| Measurement | Quantity, finite value, explicit scale and unit, denominator or sample support, availability and missing reason | Unknown unit or absent value stays unavailable |
| Timing and resources | Instrument and version, elapsed time boundary, workload, environment class, sample cadence, time zone, observation window, coverage and failures | Do not mix unmatched clocks, populations or scopes |
| Uncertainty | Repeated observations or validated interval, independent unit, pairing, interval type, level and method | Show point alone with uncertainty unavailable |

Use the existing diabetes, heart disease and 30-day readmission definitions separately. Never combine targets in a single score. Distinguish administrator overall, authorized site and global evaluation. Technical monitoring may have no study or seed. Mark genuinely irrelevant dimensions not applicable. Never invent identifiers to fill gaps.

## Comparison rules

1. Check authorization and disclosure policy before processing. A future backend must select permitted rows and suppress small cells and reconstructible totals. No protection is inferred from the demo menu. On workspace change discard previous summaries and pending callbacks. Do not expose blocked record counts.
2. Align the evaluation population, task, dataset, preprocessing, split, metric definition, threshold policy, units, scope and evaluation protocol. A local baseline evaluated on its own site cannot be ranked against a pooled global score. Use the same held-out cohort or show separate clearly labelled panels.
3. Declare the factor under study. For method comparisons hold partition conditions fixed where applicable. Label centralized runs without a partition as such and require an approved matched protocol. Retain each arm's actual model version and configuration. Do not assume a shared seed proves equivalence.
4. For IID versus non-IID comparisons change only the planned training partition, record its construction and allocation, and keep the test population fixed. Pair only matching repetitions. Use separate series and a consistent domain. Confounded arms remain descriptive.
5. For repeated trials show individual seeds and the stated aggregation rule. Keep macro averages, sample-weighted averages and pooled count metrics separate. Do not average site F1 scores and call the result pooled F1. Never treat rounds within a run as independent replicates. Use G07-approved intervals only. Explain sample count, uncertainty and incomplete runs. No automatic winner, significance or clinical claim.

## Validation and chart grammar

- Preserve observed zero. Treat absent, undefined, suppressed, unsupported, stale and failed readings distinctly. A measured zero needs a valid observation. Reject numeric strings without an approved parser, nonfinite values, negative counts and fractional counts. Allow negative signed changes. Never connect across missing rounds or silently fill gaps.
- Require defined scale metadata. Fractions stay on 0–1. Use percentage labels only after documented conversion of both points and intervals. Normalized CPU is 0–100%. Display bytes or labelled conversions with explicit decimal or binary convention. Keep elapsed seconds separate from milliseconds. Reject incompatible series before drawing.
- Check class counts and totals for consistency before computing a rate. Never infer a positive class or substitute a denominator. Do not reconstruct a curve from a scalar AUC. Withhold unsupported or policy-suppressed cells even from tooltips and alternative tables.
- Check monotonic round order, unique observations and version continuity. Flag duplicate or conflicting keys instead of silently overwriting. For normalized aggregation verify bounds and sum against the approved rounding tolerance. Do not renormalize an incomplete set.
- Use elapsed durations from a common timing basis. Report finality definition, censoring, failures, retry boundaries and units. Separate failed operations from successful timings. A latency observation does not prove that verification passed. Do not deduce freshness without an approved rule.
- Magnitude bars start at zero. Signed changes use a visible zero line. Lines and point plots disclose any restricted axis domain and preserve equal scales across comparison panels. Avoid dual axes, perspective effects, interpolated synthetic points and unlabeled color scales. Distinguish actual observations from derived summaries.
- The 3 GB planning target, 4 GB ceiling, 1 GB safety buffer and 700 MB frontend allocation belong in policy text. Development storage and build duration cannot serve as experimental performance measurements.

## Privacy and review

Only authorized aggregates and approved opaque labels may enter a chart. No raw patients, per-person scores, medical feature values, model weights, secrets, private keys, host identifiers or raw audit payloads. No sensitive browser persistence, query strings, debug logging, third-party analytics or downloads. Keep export disabled until separately authorized. G03 must settle identity, scope, redaction, error and time semantics. G07 must settle research validity. Keep Simulation Mode and the research disclaimer visible.
