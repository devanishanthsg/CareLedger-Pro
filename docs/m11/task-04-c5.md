# M11 Task 04 C5 | diabetes execution

[Approved plan](plans/C5.json) verified against the unchanged 64-file Stage B
inventory. The supervised job exited successfully. Its single-use decision
was consumed once. No retry or historical experiment replay occurred.

## Preparation and controls

One authenticated context served seeds 123 then 2026 under policy 11.
M02-04.1 eligibility and M02-05.1 partitions used split seed 42.
Diabetes used D-v1-012, 177,891 training responses in 159,743 predictor
pattern groups and 35,579 validation responses. Only the 20 features of
diabetes-expanded-v2 were transformed. Patterns cannot identify patients.
The measured counters matched one replay, 7 full and four selected fingerprint
passes, 7 mapping hash inclusions, 1 mapping loads and 3/1/2 diabetes/heart/readmission
stream starts. One training and one validation extraction produced 213,470
transformations. Other studies served provenance only. No reserved extraction
or scoring occurred.

One M07 summary read, two allocations and two deterministic rechecks passed.
Both equal thirds and 50/30/20 used seed 7101, intact groups, both classes,
conservation and 0.02 share / 0.03 prevalence bounds. Training used zero
initialization, unweighted one-epoch logistic SGD and three passes per
trajectory. The offline reference was shared only within a seed.

## Acceptance and accounting

All 120 top-level attempts and 48 nested charges completed. Checksums,
seed bindings and zero remaining allowances reconciled. All 78 attempted
fits succeeded (36 local, 6 pooled, 36 federated), with 5336730 training visits.
There were 12 primary FedAvg calls and 36 verification reconstructions.
Recovery checked 4 initializations and 12 successors including parent links.
Canonical recovery covered 18 final models and 30 logical references including
history. All 26 validation summaries reconciled to the common population
(925054 prediction visits). Verification required no new predictions.
Serialized uploads and downloads were 28782 bytes each. No network traffic
was measured. AP was primary and classification used 0.5. The three local
scores are averaged without ensembling. Performance remains private.

## Resource verification

Windows job elapsed 462.002 s, CPU 457.125 s, sampled peak 272351232 bytes.
Shared preparation took 326.531 s including authentication and allocation.
Phase timings include accounting. Publication combines aggregation,
verification and registry writes. Separate substep timings are unavailable.

| Seed | Wall s | CPU s | Fit phases s | Validation s | Initialize s | Publish s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 123 | 34.552 | 28.578 | 15.691 | 2.605 | 2.332 | 13.463 |
| 2026 | 34.51 | 28.563 | 15.77 | 2.766 | 2.576 | 13.002 |

Logical batch peak 70898 bytes, final batch 70777 bytes and aggregate private
growth 71170 bytes including control metadata. These are logical lengths.
Sampling may miss brief memory spikes. Operator-only NTFS checks passed.
Historical storage was counted by metadata only. The prior 513 passes and
one exhausted-matrix skip apply to this unchanged implementation.

The prerequisite C3 engineering and resource qualification passed before launch.

This is fixed-split development evidence. No independent clinical or
reserved-test performance claim follows from the simulation.
