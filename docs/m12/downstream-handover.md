# M12 handover to Nishanth and shared integration

The internal record schema is m12-aggregate-v1. No service, endpoint, credential, production feed or transport change is supplied. G03 requires joint approval. Consult M15 integration-handover.md at d24ce84 and the [M12 architecture](evaluation-architecture.md) before implementing an adapter.

## Identity and units

| Disease key | Ordered M03 profile | Width |
|---|---|---:|
| heart | heart-minimal-v1 | 6 |
| readmission | readmission-minimal-v1 | 13 |
| diabetes | diabetes-expanded-v2 | 20 |

Only canonical binary logistic revision 1 JSON with matching M03 schema, finite float64 state, float32 inputs, configuration and class order [0,1] is compatible. No model bytes belong in visualization records. Verify experiment and plan provenance, inventory ordinal, feature identity, model version, seed, research arm, scenario, scope, split and population before projection. Standalone original file identity has the [documented limitation](evaluation-matrix.md).

A restricted journal result carries schema, disease, arm, scenario, scope, seed, version, population, samples, provenance, ordinal, definition, units, available, limitations, metrics, undefined, predicted_counts and confusion. Resolve private bindings on the server. Use approved display identifiers only. Final version three denotes the third local or pooled pass or third federated successor. Distinguish validation from M02-05.1/testing/0. Never present earlier validation rounds as reserved observations.

- Score units are fractions. Positive class 1 uses probability ≥ 0.5. ML1–ML4 receive accuracy, positive precision, recall and F1 with binary definitions. Specificity measures the negative class recall. Balanced accuracy averages recall and specificity. Brier is mean squared probability error and lower is better.
- ML5 receives ROC-AUC. ML8 must name non-interpolated average precision or trapezoidal PR area explicitly. Never substitute methods or construct curves from summaries. Require approved support and prevalence before release.
- ML6 requires separate count disclosure. Matrix rows are true classes and columns predicted classes, both ordered 0 then 1. The rows are [TN, FP] and [FN, TP]. Verify integer counts sum to samples and column totals equal predicted_counts. Never add matrices over models sharing observations.
- ML7 compares compatible local, pooled and federated scores. Local means require three independently scored hospitals per seed. Use seeds 42, 123 and 2026. Compute paired signed gaps first, then defined-only arithmetic means and sample SD with explicit denominators. A missing operand makes the pair undefined. SD needs two defined seeds. No seed interval or pooled predictions.
- Preserve zero. A null with a reason and available=false means mathematically undefined. Withheld, incompatible or absent evidence becomes unavailable in a separate presentation state. Never turn suppressed data into zero or reveal a suppressed count through a reason.

## Proposed integration checks

1. Authenticate and authorize upstream. Restrict study, workspace and hospital scope, enforce suppression and protect against differencing. Keep private paths, digests, model data, journals, rows and patient information off the client.
2. Require scientific and disclosure review before mapping an approved subset to ResearchAnalyticsPage → Results. Keep unsupported metrics and export disabled. Clear stale evidence on scope, loading, error and logout changes.
3. Validate units, positive class, threshold, cohort, version, provenance and availability against synthetic fixtures first. Reject mismatched comparisons. Test server enforcement, count suppression and accessibility jointly before enabling real data.

See [execution evidence](task-03-combined-verification-report.md), [scientific limitations](task-04-analysis-report.md) and [closure](task-05-verification-report.md). Shared partitions, previous auditing and simulated hospitals limit generalization. No clinical validation or reserved-driven model choice is authorized.
