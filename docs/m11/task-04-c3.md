# M11 Task 04 C3 | diabetes execution

[Approved plan](plans/C3.json) verified against the unchanged 64-file Stage B
inventory. The supervised job exited successfully. Its single-use decision
was consumed once. No retry or historical experiment replay occurred.

## Preparation and controls

One authenticated context served seed 42 under policy 11.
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

All 60 top-level attempts and 24 nested charges completed. Checksums,
seed bindings and zero remaining allowances reconciled. All 39 attempted
fits succeeded (18 local, 3 pooled, 18 federated), with 2668365 training visits.
There were 6 primary FedAvg calls and 18 verification reconstructions.
Recovery checked 2 initializations and 6 successors including parent links.
Canonical recovery covered 9 final models and 15 logical references including
history. All 13 validation summaries reconciled to the common population
(462527 prediction visits). Verification required no new predictions.
Serialized uploads and downloads were 14364 bytes each. No network traffic
was measured. AP was primary and classification used 0.5. The three local
scores are averaged without ensembling. Performance remains private.

## Resource verification

Windows job elapsed 430.757 s, CPU 421.969 s, sampled peak 276115456 bytes.
Shared preparation took 350.913 s including authentication and allocation.
Phase timings include accounting. Publication combines aggregation,
verification and registry writes. Separate substep timings are unavailable.

| Seed | Wall s | CPU s | Fit phases s | Validation s | Initialize s | Publish s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 42 | 36.161 | 29.922 | 16.325 | 2.721 | 2.431 | 14.21 |

Logical batch peak 37223 bytes, final batch 37102 bytes and aggregate private
growth 37264 bytes including control metadata. These are logical lengths.
Sampling may miss brief memory spikes. Operator-only NTFS checks passed.
Historical storage was counted by metadata only. The prior 513 passes and
one exhausted-matrix skip apply to this unchanged implementation.

C5 qualifies on engineering and resource evidence. Taking preparation once,
doubling all remaining elapsed time and adding 25% projects 638.25 s. Adding
25% to sampled memory projects 329.16 MiB. Sequential seeds share immutable
arrays. These estimates are below 1800 s and 1024 MiB, without a guarantee.
Performance scores did not influence qualification.

This is fixed-split development evidence. No independent clinical or
reserved-test performance claim follows from the simulation.
