# M11 Task 04 C4 | readmission execution

[Approved plan](plans/C4.json) verified against the unchanged 64-file Stage B
inventory. The supervised job exited successfully. Its single-use decision
was consumed once. No retry or historical experiment replay occurred.

## Preparation and controls

One authenticated context served seeds 123 then 2026 under policy 11.
M02-04.1 eligibility and M02-05.1 partitions used split seed 42.
Readmission used R1 and R2, 64,786 training encounters in 46,425 whole
patient groups and 12,957 validation encounters. Only the 13 intake features
of readmission-minimal-v1 were transformed.
The measured counters matched one replay, 8 full and four selected fingerprint
passes, 12 mapping hash inclusions, 3 mapping loads and 1/1/4 diabetes/heart/readmission
stream starts. One training and one validation extraction produced 77,743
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
fits succeeded (36 local, 6 pooled, 36 federated), with 1943580 training visits.
There were 12 primary FedAvg calls and 36 verification reconstructions.
Recovery checked 4 initializations and 12 successors including parent links.
Canonical recovery covered 18 final models and 30 logical references including
history. All 26 validation summaries reconciled to the common population
(336882 prediction visits). Verification required no new predictions.
Serialized uploads and downloads were 24174 bytes each. No network traffic
was measured. AP was primary and classification used 0.5. The three local
scores are averaged without ensembling. Performance remains private.

## Resource verification

Windows job elapsed 424.565 s, CPU 420.172 s, sampled peak 266186752 bytes.
Shared preparation took 301.235 s including authentication and allocation.
Phase timings include accounting. Publication combines aggregation,
verification and registry writes. Separate substep timings are unavailable.

| Seed | Wall s | CPU s | Fit phases s | Validation s | Initialize s | Publish s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 123 | 29.473 | 24.109 | 12.853 | 1.99 | 2.304 | 11.969 |
| 2026 | 26.159 | 20.531 | 11.477 | 1.859 | 2.217 | 10.276 |

Logical batch peak 66481 bytes, final batch 66360 bytes and aggregate private
growth 66753 bytes including control metadata. These are logical lengths.
Sampling may miss brief memory spikes. Operator-only NTFS checks passed.
Historical storage was counted by metadata only. The prior 513 passes and
one exhausted-matrix skip apply to this unchanged implementation.

The prerequisite C2 engineering and resource qualification passed before launch.

This is fixed-split development evidence. No independent clinical or
reserved-test performance claim follows from the simulation.
