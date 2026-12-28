# M03 · Engineering completion

Monish · 6/6 tasks implemented and verified. Nishanth peer review and scientific approval pending. M04 has not started. Base f50e4d9d298af2bc184630360869282777c71990 on feature/ml-m03-feature-engineering.

The [integration tests and audit](../../tests/test_feature_engineering_integration.py) compare the [derived registry](feature-registry.json) and [integrated results](integrated-verification.json) against the published per-study evidence. Six float32 specifications retained their ordered coordinates, fixed policies and SHA-256 identities. All non-timing study evidence reconciled. M02-04.1 and M02-05.1 seed 42 remain unchanged. All four acquisition checksums, frozen manifest and assignment digests matched.

| Task | Train / validation / test | Widths | Test observations matching training, minimal / expanded |
|---|---|---|---|
| Diabetes | 177891 / 35579 / 35579 | 14 / 20 | 35551 (99.92%) / 34575 (97.18%) |
| Heart | 216 / 43 / 44 | 6 / 18 | 7 (15.91%) / 0 |
| Readmission | 64786 / 12957 / 12959 | 13 / 25 | 12759 (98.46%) / 1025 (7.91%) |

Totals 242893 / 48579 / 48582, or 340054 observations evaluated twice. Zero dropped, invalid or nonfinite outputs. All three readmission patient intersections were empty across 65044 groups. The public supervised interface separates outcomes from selected predictors on each original row. Synthetic checks independently compare emitted pairs with the fixture. Each of three independently constructed clients per specification retained identical probe bytes despite different synthetic category distributions. Cross-task, variant, revision, output order, vocabulary, transformation and dtype changes failed compatibility as intended.

Baseline 217 tests in 5.022 s. Final 230 in 5.042 s including 13 additions. Both passed. pip check clean. The successful CPU audit used one verified session (851.240 s), diabetes 71.852 s, heart 0.817 s, readmission 50.713 s, total 974.621 s. Peak working set 201420800 bytes. Initial project 287585553 bytes including environment 228376991 bytes, external data 41918542 bytes. No installs or stored vectors.

## Scientific review

Repeated vector matches measure representation coverage, without establishing patient identity, leakage or predictive accuracy. All eligible readmission visits remain grouped by patient. Account for repeated-measure dependence, outside care, incomplete follow-up, planned returns and ambiguous day 30. The expanded condition assumes discharge-time availability of stay summaries and lab categories. Diagnosis count remains withheld. Survey diabetes status is cross-sectional, sensitive to self-report and behavioral changes following diagnosis. Cleveland has only 44 test observations including 20 positives. Its expanded workup may occur much later than intake. Review demographic, access and referral proxies in all three tasks.

Nishanth should review these assumptions and the prospective evaluation plan before comparative claims. No feature selection from test overlap. A future sensitivity study could predeclare a representation and connect observations sharing either an original group or an exact encoded pattern. Assess connected-component size and class support first. If feasible and independently approved, assign whole components under a new split version with fresh evaluation governance. Large connected groups may prevent a meaningful split. Preserve today's master freeze regardless.

The [M04–M12 handover](model-training-handover.md) specifies downstream use. Client checks cover synthetic preprocessing only. Cross-language verification, authenticated C-FIX-01 distribution and scoped client access remain open. No real client allocation, model fitting, scoring or FedAvg occurred.

## Reproduce from the repository root

```powershell
.\.venv-ml\Scripts\python.exe -m pip check
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv-ml\Scripts\python.exe -B -m tests.test_feature_engineering_integration D:\CareLedger-Pro-data
```

The last command is separate from synthetic regression. It emits aggregate JSON to stdout. Only this execution's evidence includes an additional Windows peak working set reading taken from the audit Python process immediately after the audit. Timings vary. The first comparison attempt stopped on Python tuple versus JSON list equality. The final comparator serializes to JSON before comparing, retains order and ignores only timing keys in study reports. A regression test checks both equal and reordered arrays. No prior study was modified.
