# M15 integration handover

Monish → Nishanth · Frontend capability only · [Review checklist](module-completion-report.md)

## Evidence boundary

No production research feed is connected. The inputs below describe internal presentation objects. G03 must approve transport, authorization, identity, error and redaction rules. G07 must approve methodology, release thresholds, interpretation and statistical claims. G08 must review profiling overhead and limits. Each upstream owner must provide genuine evidence before enabling a panel.

Use only approved public display labels. Enforce scope and count suppression before transfer, including protection against differencing across queries. Never supply patient rows, host identifiers, paths, raw proof material, secrets or private contributions. Explicit boolean flags are display checks only. Keep export off. Clear previous evidence on scope, study, workspace, loading, error or logout transitions.

## Provisional component inputs

- ResearchAnalyticsPage → Results receives the selected view and workspace. An approved adapter would supply available records with metadata, values and optional matrix. Pass only one authorized study and evaluation scope. Convert suppressed data to unavailable before rendering. Model metadata includes task, versions, split, seed, partition, training configuration, class and metric definitions. Preserve explicit units and any supplied interval method and level. Do not infer support counts from a score.
- Results evidence.history and evidence.pair feed AnalyticsEvidence. TrainingEvidence receives one scoped experiment with rounds, weights and resources on /learning. Keep weights disabled without explicit disclosure approval. Confirm any local training subset relationship.
- LedgerOverhead receives panels on the explorer or evidence.overhead in analytics. Require source, definition, operation, experiment, validators, configuration, workload, interval, windowMs and sampleCount. Use Task 06 and 08 reports for outcome conventions.
- ResourceTrends receives operational panels on monitoring or evidence.resources in research. Require explicit source, scope, mode, experiment and definitions. Keep project policy separate. Select bounded windows upstream and preserve unknowns. Do not silently downsample or truncate.

Access codes below define the handover boundary. A means administrator only. S means administrator or explicitly released own-site or authorized global evidence. L means administrator or own hospital only. C means S with separate aggregate count release. P means administrator or explicitly approved summary percentiles without observations. D means deferred with no delivery. In every case the server must restrict the source data first.

| ID | Evidence owner | Access | Provisional measurement | Validation and pending integration |
|---|---|---|---|---|
| ML1 | M12 | S | Accuracy · correct/total | Validate fraction or percent and nonzero denominator when supplied. Require evaluation counts upstream. |
| ML2 | M12 | S | Precision · class-counts | Require positive class or class set and averaging. Confirm prediction support and threshold upstream. |
| ML3 | M12 | S | Recall · class-counts | Require compatible class conventions. No actual positives means undefined. |
| ML4 | M12 | S | F1-score · class-counts | Match averaging and class conventions. Report undefined for zero denominator. |
| ML5 | M12 | S | ROC-AUC · roc-integral | Require class support. Summary only. Never reconstruct a curve. |
| ML6 | M12 | C | matrix · axes, labels, counts, sampleCount | Check orientation, square dimensions, integer counts and total. Suppress the matrix if disclosure is unsafe. |
| ML7 | M10–M12 | S | Method arms · Local-only, Centralized, Federated | Compare complete arms per metric. Match seeds, population, lineage, protocol, calculation and interval conventions. |
| ML8 | M12 | S | PR-AUC · average-precision or trapezoidal | Do not mix methods. Supply prevalence and positive support for interpretation. |
| FL1 | M09, M10, M12 | S | history · federated checkpoints with round, model and measurement | One study and protocol per trajectory. Round zero needs initial evaluation. Leave gaps. Separate loss by objective. |
| FL2 | M11, M12 | A | pair · two federated runs with partition recipes | Hold seed, evaluation conditions and positive round fixed. Only the planned partition changes. |
| FL3 | M07–M09 | L | rounds · per-site updates | Unique positive rounds. Missing is unknown. Submission does not establish acceptance. |
| FL4 | M09 | A | weights · accepted ledger, rule, completeness and entries | Unique approved sites in the same round. Complete sum within 1e-9 of one. No inferred counts or normalization. |
| FL5 | M09, N15 | L | resources · download, upload, round or total bytes | Separate estimated/measured and payload/traffic. Define endpoint and retry rules. No inferred totals. |
| FL6 | M08, M09, M11 | L | resources · local, aggregation, round or total duration | Normalize s or ms to ms. Separate wall and summed client times. Supply completed spans only. |
| BC1 | N09, N10, N15 | P | latency · confirmed sample, window, median, P95, P99, attempts | Order supplied statistics and match counts. Only finality qualifies. Separate timeouts and failures. |
| BC2 | N13–N15 | A | audit · check operation, outcome and duration | Match timing boundaries and workload. Omit incomplete spans and label failures. |
| BC3 | N12, N15 | A | hash · artifact bytes, algorithm, elapsed time, outcome | Group by exact size and configuration. A timing is not a verification result. |
| BC4 | N11, N14, N15 | A | proof · scheme, depth, optional siblings and algorithm | Separate depth from sibling count. Match algorithms for comparisons. Failed checks may exit early. |
| BC5 | N09, N15 | A | storage · height, absolute bytes, optional delta and event | Distinct heights, nonnegative sizes, signed changes. Break steps across missing heights. |
| BC6 | N09, N10 | D | Finalized throughput | Deferred. Needs finality-qualified counts over a defined window. |
| RE1 | M08, M09, M11, N15 | S | CPU utilization · elapsedMs, %, level and cpuBasis | Capacity 0–100 or summed cores. Require scope, workload, environment and sampling protocol. |
| RE2 | M08, M11, N15 | S | Memory consumption · elapsedMs, bytes, level and memoryBasis | Resident and virtual are separate. Display bytes and binary MiB. Peaks cover supplied samples only. |
| RE3 | N15, G08 | S | Disk storage growth · startMs, endMs, size and change | Compare matching logical or allocated scopes only. No overlapping intervals or inferred changes. |
| RE4 | N15 | D | API latency percentiles | Deferred. Needs an approved operation definition, window, failure handling and coverage. |

## Before connecting

1. Review differences from the planning inventory. Hospital global model views allow only Federated. Site comparisons must remain local. Confirm every disclosure exception in G03 and G07 before enabling the service.
2. Record source version, collection protocol, independent sampling unit and missing reasons. Keep model support, thresholds and prevalence in evaluation evidence. Current score tables present supplied scores and bounds, not a complete statistical report.
3. Exercise incompatible, missing, suppressed and out-of-order evidence in isolated tests. Compare every chart with its table. Review each scope with positive and negative access cases. Require real backend tests before release.
4. Repeat the regression guide, responsive and assistive technology checks. Keep the simulation disclaimer and unavailable states until delivery is approved.
