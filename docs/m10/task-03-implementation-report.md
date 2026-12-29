# M10 Task 03 | Implementation report

The existing feature/ml-m10-global-model-management branch started clean at the
local and remote Task 02 tip ef91a3457e7ec20e054c9d0eed90c271e7eb8700.
Its parent e737e3b8ae427c1af75debe86aed6acd2f163217 follows M09
a053b754d27b1a69498ee376b1efd0e13fc511d2. Historical M08 and M09
manifest checks and Task 01–02 Git blob comparisons passed before and after development.

The two new modules implement [provenance](contribution-provenance.md) and
[controlled advancement](successor-lifecycle.md). No historical file changed.

## Verification

Existing ML environment, CPU, unittest discovery under tests with fail-fast and call
profiling including worker threads. 461 tests in 124.019 seconds, 460 passed, zero
failures or errors. NumericalMatrix.test_matrix_once skipped intentionally for lack
of an explicit fit budget. The M09 experiment runner was excluded.

| Suite-wide operation | Successful returns | Rejections including injected errors |
| --- | ---: | ---: |
| Direct synthetic aggregate | 64 | 12 |
| Nested aggregate during verification | 85 | 4 |
| Candidate verification | 57 | 42 |
| Lifecycle acceptance including retries | 15 | 25 |

Nested calls overlap with outer counts. Two successful returns were identical retries.
The [12 added methods](../../tests/test_model_lifecycle.py) cover the following scenarios.

| Scenario numbers | Evidence |
| --- | --- |
| 1–6, 14, 26 | Verified zero, invalid origins, versions 1 and 2 at rounds 7 and 90000, immutable history and equal model content |
| 7–13 | Canonical site order, independent payload hashes and counts, altered digest and rehashed malformed or fraudulent evidence |
| 15–22 | Forgery, independently valid foreign contexts, parent mismatches, stale requests and non-increasing rounds |
| 23–25, 27 | Immediate and historical retries, changed roster, different keys, distinct local states with equal mean |
| 28–32 | Mutation during verification, uint32 limits, injected digest failure, two concurrent contenders with one winner |
| 33–36 | Partial pair and complete trio, five profile shapes, fixed diagnostics |

No new dependencies, genuine access, research training, evaluation, persistence or
backend publication. Baseline combined storage was 331,227,199 bytes including the
environment once. New source totals 7,815 bytes. Final Git and storage evidence is
reported externally after publication. Engineering scope ends at in-memory acceptance.
Task 04 persistence and recovery remain outstanding.
