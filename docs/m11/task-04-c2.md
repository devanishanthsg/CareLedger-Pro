# M11 Task 04 C2 | readmission execution

[Approved plan](plans/C2.json) verified against the unchanged 64-file Stage B
inventory. The supervised job exited successfully. Its single-use decision
was consumed once. No retry or historical experiment replay occurred.

## Preparation and controls

One authenticated context served seed 42 under policy 11.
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

All 60 top-level attempts and 24 nested charges completed. Checksums,
seed bindings and zero remaining allowances reconciled. All 39 attempted
fits succeeded (18 local, 3 pooled, 18 federated), with 971790 training visits.
There were 6 primary FedAvg calls and 18 verification reconstructions.
Recovery checked 2 initializations and 6 successors including parent links.
Canonical recovery covered 9 final models and 15 logical references including
history. All 13 validation summaries reconciled to the common population
(168441 prediction visits). Verification required no new predictions.
Serialized uploads and downloads were 12060 bytes each. No network traffic
was measured. AP was primary and classification used 0.5. The three local
scores are averaged without ensembling. Performance remains private.

## Resource verification

Windows job elapsed 347.733 s, CPU 341.297 s, sampled peak 262660096 bytes.
Shared preparation took 279.071 s including authentication and allocation.
Phase timings include accounting. Publication combines aggregation,
verification and registry writes. Separate substep timings are unavailable.

| Seed | Wall s | CPU s | Fit phases s | Validation s | Initialize s | Publish s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 42 | 26.006 | 20.344 | 11.391 | 1.694 | 2.132 | 10.489 |

Logical batch peak 34989 bytes, final batch 34868 bytes and aggregate private
growth 35030 bytes including control metadata. These are logical lengths.
Sampling may miss brief memory spikes. Operator-only NTFS checks passed.
Historical storage was counted by metadata only. The prior 513 passes and
one exhausted-matrix skip apply to this unchanged implementation.

C4 qualifies on engineering and resource evidence. Taking preparation once,
doubling all remaining elapsed time and adding 25% projects 520.49 s. Adding
25% to sampled memory projects 313.12 MiB. Sequential seeds share immutable
arrays. These estimates are below 1800 s and 1024 MiB, without a guarantee.
Performance scores did not influence qualification.

This is fixed-split development evidence. No independent clinical or
reserved-test performance claim follows from the simulation.
