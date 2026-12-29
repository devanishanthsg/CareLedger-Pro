# M10 Task 05 | Integrated verification and handover

Clean feature/ml-m10-global-model-management matched the GitHub Task 04 tip
64a09f02671de18904667cf5476527cfc7f32779. Prior ML branches were present.
M08 and M09 evidence checks passed. The [closure report](module-closure-report.md)
records all five tasks and review checklist. The [handover](m11-handover.md)
proposes future comparisons only. The issuer owns M08 client closure according
to local_training.train_local, correcting the older handover wording for future use.

The [manifest](module-verification-manifest.json) hashes changed files at their
individual Git publications, reconciles the latest versions with current bytes
and separately hashes Task 05 documents and test. It excludes itself and the
containing commit. Task 03 lifecycle blob 0578aaf2ae6e060eb73ea701ad7548e021f723e7
and Task 04 blob 1aeb80407fba6d90cbdc6f639007d817afec410b differ only by the
authorized seven-line recovery bridge. No runtime source changed in Task 05.

## Fresh execution

Existing CPU environment, Python -B, unittest discovery under tests, fail-fast,
main and worker call profiling. Ran 474 tests in 202.153 seconds, 473 passed,
zero failures and errors. NumericalMatrix.test_matrix_once skipped for explicit
fit budget. The M09 research runner stayed outside discovery. Existing legacy
synthetic fits were limited to regression coverage.

One [new method](../../tests/test_m10_closure.py) links four grouped checks
across modules. It pins the four metadata schema tags and version identity,
reconciles provenance and payload bytes, rejects a stale operation after reopen
and requires exact M08 restored serialization. Existing Tasks 02, 03 and 04
group 32, 36 and 40 requested scenarios respectively. Scenario counts overlap
and do not represent additional test methods.

| Suite-wide calls | Normal | Exceptional |
| --- | ---: | ---: |
| initialize | 19 | 2 |
| publish | 19 | 12 |
| recover | 12 | 15 |
| get | 5 | 8 |
| distribute | 11 | 7 |
| Internal commit | 33 | 5 |
| Lifecycle accept | 38 | 31 |
| Candidate verification | 86 | 43 |
| Direct aggregate | 85 | 12 |
| Nested reconstruction | 115 | 4 |

Counts overlap. Exceptional returns include expected rejections and injected
faults. An uncertain publication can already have committed. Task-owned temporary
directories cleaned up on context exit. Peak summed logical file lengths at staging
checkpoints were 4,318 bytes for closure and 6,272 bytes for registry regression.
No physical allocation inference. Starting combined storage was 331,325,145 bytes
including the environment once. Final storage and remote equality are measured
after publication and reported externally.

Zero expenditure, no installation, no genuine data, parameters, private evidence
or consumed receipt access. No research training, validation, reserved testing,
operational registry, backend changes or blockchain work. M11 execution requires
separate approval. Formal independent review remains pending.
