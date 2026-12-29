# M10 Task 04 | Implementation report

Clean local and remote feature/ml-m10-global-model-management started at
72ae5589b5a966b23df3046f2ea4a815acbab979. Ancestry through Tasks 02 and 01
to M09, historical M08/M09 fingerprints and M10 source and documentation passed.
The private Lifecycle bridge supports isolated acceptance after recovery without
reimplementing Task 03. Historical lifecycle Git blob at Task 03 was
0578aaf2ae6e060eb73ea701ad7548e021f723e7. The extended blob is
1aeb80407fba6d90cbdc6f639007d817afec410b. Registry source SHA-256 is
d88d1bde9b57761715179cc5d7ebe54326b92bb6fe5f93dfeab7610bf0182bad.

See [storage and publication](local-model-registry.md) and
[recovery and distribution](distribution-and-recovery.md) for interfaces and limits.

## Verification evidence

Existing environment, CPU, fail-fast unittest discovery under tests with main and
worker call profiling. 473 tests in 191.052 seconds. 472 passed, zero failures and
errors. Only NumericalMatrix.test_matrix_once skipped for explicit fit budget.
No historical matrix replay. The 12 new methods group 40 requested scenarios.

| Cases | Coverage |
| --- | --- |
| 1–6 | Zero, repeated creation, advanced head preservation, five profiles, canonical payload and digest |
| 7–13 | Two successors, unchanged immutable objects, content deduplication and current and exact reads |
| 14–18 | Independent M08 restoration, rejected profile and parent mismatches |
| 19–25 | Forgery, conflicts, changed history with identical mean, reopened retries and stale parent |
| 26–32 | Damaged files, rehashed parent mismatch, missing ancestor, malformed pointer, traversal and directory substitution |
| 33–40 | Interrupted fsync, replacement failure before and after swap, orphans, concurrent handles, low space and safe errors |

| Profiled calls | Normal returns | Exceptional returns |
| --- | ---: | ---: |
| initialize | 18 | 2 |
| publish | 18 | 12 |
| recover | 12 | 15 |
| get | 5 | 8 |
| distribute | 10 | 6 |
| Internal commit | 31 | 5 |
| Lifecycle accept | 37 | 31 |
| Candidate verification | 84 | 43 |
| Direct synthetic aggregate | 84 | 12 |
| Nested reconstruction | 113 | 4 |

Counts overlap and include expected failures. An exception after replacement can
still leave a committed result. Reopening and retry confirmed one successor.

Test-owned temporary directories were automatically cleaned. Peak summed file lengths
at staging checkpoints reached 6,272 bytes, including the pending pointer. This measures
logical bytes, excluding filesystem allocation overhead. Combined baseline storage
331,272,337 bytes includes the ML environment once. Final Git and storage results
are reported after publication. No new dependencies, genuine inputs, additional
research fits, evaluation, operational store, network distribution or ledger activity.
Task 05 integrated verification remains pending.
