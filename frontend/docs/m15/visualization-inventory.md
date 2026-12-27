# Visualization inventory

This is the original planning inventory. See the [verified implementation matrix](module-completion-report.md) for actual display choices and the [integration handover](integration-handover.md) for current provisional scope restrictions.

See [architecture](visualization-architecture.md) and [data requirements](data-requirements.md). Each row is a planned view. No recorded experiment is implied.

Mandatory means core research scope once evidence and approvals exist. Optional means useful supporting analysis. Future means deferred pending instrumentation or research decisions. Every row inherits G03 for integration and G07 for research claims. Module references below are proposed evidence dependencies, pending confirmation.

**Access** — A permits authorized administrators only. S permits administrators within scope and hospitals for their own approved aggregates or separately authorized global summaries. S never permits peer-site results, private contributions or reconstruction by subtraction. Apply server-side restrictions before transfer. In M14 the hospital global view is federated only. No export.

**Reading the tables** — Each alternative is a captioned data table with labelled headers and a text summary. Include units, provenance and missing reasons. Never substitute a measured zero for an absent observation.

## Model evaluation

| ID | Priority | Question and display | Required inputs | Unit | Source and dependencies | Access | Missing rule | Accessible alternative | Interpretation limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ML1 | Mandatory | Overall correctness, method dots | Correct and evaluated counts, score | fraction 0–1 | Evaluation summary M12 | S | No evaluated cases means undefined | Counts and score by method | Imbalance can mask minority errors |
| ML2 | Mandatory | Reliability of positive predictions, dots | True and false positives, class, threshold | fraction 0–1 | Class report M12 | S | No predicted positives means undefined | Positive predictions and precision | Sensitive to prevalence |
| ML3 | Mandatory | Detection among actual positives, dots | True positives, false negatives, class, threshold | fraction 0–1 | Class report M12 | S | No actual positives means undefined | Support and recall | Omits false positive burden |
| ML4 | Mandatory | Balance recall and precision, dots | True positives, false positives and negatives, averaging rule | fraction 0–1 | Class report M12 | S | Zero F1 denominator means undefined | F1 and averaging rule | Macro, weighted and binary scores differ |
| ML5 | Mandatory | Ranking discrimination where applicable, AUC points | Score-based AUC, class support, evaluation procedure | area 0–1 | Ranking evaluation M12 | S | Missing scores or single class means unavailable | AUC, class counts and interval | Neither calibration nor threshold performance |
| ML6 | Mandatory | Error direction, labelled confusion matrix | Actual rows, predicted columns, class order and threshold | case count | Authorized aggregate M12 | S | Mask suppressed cells and revealing totals | Count grid with row and column headings | Normalized rates need explicit denominator |
| ML7 | Mandatory | Compare training approaches, grouped points per metric | Matched local-only, centralized and federated arms, seeds, test cohort and scope | fraction 0–1 per metric | Experiment register M11 and evaluation M12, versions M10 | A | Mark missing arms and withhold incompatible rankings | One row per method and scope | Separate site baselines from pooled results |
| ML8 | Optional | Rare class performance, PR-AUC points | PR area, positive prevalence, integration rule | area 0–1 | Ranking evaluation M12 | S | Undefined without positive support | PR area and prevalence | Average precision and interpolated area differ |

## Federated learning

| ID | Priority | Question and display | Required inputs | Unit | Source and dependencies | Access | Missing rule | Accessible alternative | Interpretation limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FL1 | Mandatory | Learning across rounds, separate line panels | Round index, loss definition, evaluation metric, split, checkpoint | rounds, objective units or fraction 0–1 | Round history M09, M10 and M12 | S | Break lines at absent rounds | Ordered round and score rows | Stopping early does not establish convergence |
| FL2 | Mandatory | Sensitivity to partitioning, paired dots | Matched arms, partition recipes, seed pairs and common evaluation | fraction 0–1 | Controlled runs M11 and M12 | A | Show unpaired arms without paired delta | Rows for IID and non-IID per seed | Other changed conditions confound attribution |
| FL3 | Mandatory | Participation continuity, round grid | Eligible, selected, completed and accepted site flags | hospitals per round and categorical state | Coordinator records M09 | A | Unknown differs from excluded | Site by round status | Selected does not imply contributed |
| FL4 | Mandatory | Aggregation influence, horizontal bars | Applied coefficient, accepted set, round and weighting rule | normalized share 0–1 | Aggregation trace M09 | A | Incomplete or invalid set blocks composition | Site weight by round | Weight does not measure quality and may reveal site size |
| FL5 | Mandatory | Communication cost, per-round paired bars | Sent and received bytes, endpoint boundary, retries | bytes per round | Transfer counters M09 and relevant N09–N15 instrumentation | A | Flag incomplete capture and omit total | Round by direction | Avoid double counting both ends |
| FL6 | Mandatory | Runtime by method, points per run | Start and finish or elapsed time, completion state, environment | seconds per run | Timed experiments M09 and M11 | S | Unfinished runs labelled separately | Run duration and completion | Separate wait time from compute time |

## Blockchain research

| ID | Priority | Question and display | Required inputs | Unit | Source and dependencies | Access | Missing rule | Accessible alternative | Interpretation limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BC1 | Mandatory | Confirmation delay, median and percentile dots | Submission and confirmed finality, window and sample count | ms | Finality observations N09–N15 | A | Pending shown separately without duration | Window, confirmed count and latency | Submission alone is not finality |
| BC2 | Mandatory | End-to-end audit cost, duration dots | Audit check boundaries, outcome and workload | ms per check | Audit verifier N09–N15 | A | Omit incomplete spans | Check type, outcome and duration | May already include component checks |
| BC3 | Mandatory | Model hash verification cost, size-binned dots | Artifact size, version, verification duration and outcome | bytes and ms | Artifact verifier N09–N15 and M10 | A | No paired timing means unavailable | Size band and check duration | Hash agreement cannot validate clinical quality |
| BC4 | Optional | Proof processing cost, dots by path depth | Proof depth, duration, outcome and procedure | levels and ms | Merkle verifier N09–N15 | A | Unsupported proof means not applicable | Depth and elapsed time | Compare like proof formats only |
| BC5 | Mandatory | Persistent ledger growth, step line | Ordered ledger snapshots, store boundary and pruning events | bytes by UTC time | Ledger store instrumentation N09–N15 | A | Gap across missing snapshots | Time, size and signed change | Pruning can reduce stored bytes |
| BC6 | Future | Finalized throughput, window bars | Finalized count, elapsed window and workload | transactions/s | Finality counters N09–N15 | A | No valid window means unavailable | Count, interval and rate | Offered traffic differs from committed throughput |

## Resource efficiency

| ID | Priority | Question and display | Required inputs | Unit | Source and dependencies | Access | Missing rule | Accessible alternative | Interpretation limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RE1 | Mandatory | Processor demand, time series | Sample time, process scope, interval and normalization | % of defined CPU capacity | Experiment profiler M11 and N09–N15 | A | Gap across missed samples | Timed utilization rows | Core and host percentages differ |
| RE2 | Mandatory | Memory pressure, line and labelled peak | Resident memory samples, process scope and sampling cadence | bytes | Experiment profiler M11 and N09–N15 | A | Partial peak labelled observed only | Timestamped memory and observed peak | Sampling can miss spikes |
| RE3 | Optional | Disk growth, signed changes around zero | Comparable storage snapshots, scope and cleanup markers | bytes per interval | Storage telemetry N09–N15 | A | Require both interval boundaries | Start, end and signed delta | Ledger may already be included |
| RE4 | Future | Request latency, percentile dots by operation | Operation class, window, sample count, timeout count and durations | ms per request | Backend timing summaries N09–N15 | A | Missing durations excluded with coverage note | Operation, count and percentiles | Separate server time from network and client time |

All measurement sources are logical producers. No specific N-module assignment, service availability or transport format is assumed.
