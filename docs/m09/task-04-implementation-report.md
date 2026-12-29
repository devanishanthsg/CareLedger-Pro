# M09 Task 04 | Integrated synthetic verification

Monish · independent review assigned to Nishanth

The clean M09 branch matched origin at fb0e10d0d46e97102196b93f363b506feca3cd00. Verified Task 02, Task 01 and M08 ancestry, 26 historical M08 entries and 12 M09 files. No historical or shared runtime edits. See the [interface](candidate-verification.md), [tests](../../tests/test_m09_candidate_verification.py) and [measured evidence](synthetic-verification-results.json).

## Ordinary regression run

The existing environment ran unittest discovery with fail-fast and Python call profiling for separate counters. The 428 historical tests plus seven new methods yielded 435 tests in 60.822 s, 434 passes, no failures or errors and one intentional skip, NumericalMatrix.test_matrix_once. Ordinary synthetic legacy fits were allowed. New tests do no fitting.

Outside the experiment, 51 direct aggregation calls returned 39 candidates and 12 expected rejections. Of 42 verification calls, three succeeded and 39 rejected tampered or invalid evidence. These verification calls invoked aggregation 32 times, with 28 returns and four admission rejections. Other failures stopped before reconstruction. Rejection tests cover metadata, status, changed coefficients and bias, rehashed replacements, noncanonical bytes, nonfinite values, stale evidence, invalid participation and type confusion. Positive tests cover immutable inputs, repeated checks and authorized partial participation.

## One-time experiment

For each of diabetes-expanded-v2, heart-minimal-v1, heart-expanded-v2, readmission-minimal-v1 and readmission-expanded-v2 the following four cases passed. All counts are synthetic. Tags are fixture metadata only, with no allocation replay.

| Case | Expected A/B/C | Accepted | Total | Weights in accepted order |
| --- | --- | --- | ---: | --- |
| A | 20/20/20 | A,B,C | 60 | 1/3, 1/3, 1/3 |
| B | 50/30/20 | A,B,C | 100 | 0.5, 0.3, 0.2 |
| C | 25/10/25 | A,C | 50 | 0.5, 0.5 |
| D | 80/10/20 | A,C | 100 | 0.8, 0.2 |

A and B required full participation. C and D authorized partial participation with quorum two. The absent B count of ten is a fixture choice excluded from both denominators. Ascending and reversed orders matched in all 20 pairs. There were 40 primary aggregations, 40 successful checks, one recomputation per check and 20 independent vector reference calculations. Both runs per cell matched the reference exactly after binary64 rounding.

Sequential CPU matrix wall time was 7.828635 s and process CPU 7.671875 s. Primary calls took 2.277512 s, verification including reconstruction 4.248918 s and reference calculation 0.006825 s. Verification cost 1.866 times the primary time in addition to the primary work. Matrix wall time also covers setup and comparisons. Windows process peak working set was 155,021,312 bytes including interpreter and imports. Canonical payloads were 798, 524, 754, 670 and 899 bytes respectively in the profile order above. These sizes exclude transport. No genuine performance projection is justified.

No genuine records, private evidence, training receipt contents, genuine updates, research fits, evaluations, registry writes or version changes were used. Storage baseline 331,047,162 bytes including the environment. Post-publication sizes and hashes accompany the execution report. Task 05 closure and M10 remain outside this task.
