# M11 Task 02 | Synthetic engineering verification

Owner Monish. Nishanth review pending. No genuine data, clinical results or
scientific comparison. Existing feature/ml-m11-comparative-experiments started
clean at synchronized 199c6708f951b02e02b576cf925866fc21ce5fef, parent
996b1056d8ecf3e5bbef599bc41db82df34dd2f6. Historical module branches,
M08–M10 manifests and M11 Task 01 documents were preserved.

See [authorization](experiment-authorization-implementation.md),
[runner](comparative-runner.md) and [measured results](synthetic-integration-results.json).
No M08–M10 extension or new dependency was required. M11 wraps the existing
synthetic boundary. The separate offline comparator uses existing settings and
one SGD fit per reservation instead of a multi-epoch training helper.

## Verification and evidence

Full fail-fast unittest discovery in the existing CPU environment ran 488 tests
in 255.749 seconds, 487 passed, zero failures or errors. The sole intentional
skip was NumericalMatrix.test_matrix_once. M09 experiment replay remained disabled.
The 14 new ordinary methods use separate temporary accounting, mock operations
and synthetic evaluation. They do not launch the integration.

| Requested checks | Evidence |
| --- | --- |
| 1–6 | Pinned canonical digest, invalid identities, population, profile, seed, issuer and expiry tests |
| 7–12 | Reservation readback, single claim, failures, exhaustion, reopen, unresolved final write and replay refusal |
| 13–17 | Denied testing and pooled substitution, partition coverage, six independent local trajectories, one fixed shared reference |
| 18–24 | Two zero heads, three-site M09 admission and weighted aggregate, nested verification, M10 recovered histories and measured totals |
| 25–30 | Threshold ties, undefined precision, successful and interrupted cleanup, publication fault accounting, existing M10 fault injection and exclusive marker |
| 31–32 | Exact counters, schema-limited aggregate evidence review and fixed scope rejection diagnostics |

## One authorized execution

Plan SHA-256 310413992656dba35b12bbade1a2073881a6bf0cae7e8070629dbf8c266e7315.
Both 20/20/20 and 30/18/12 synthetic scenarios used the same 60 numerical
training and 12 separate validation rows, six features, seed 42, three rounds
and one epoch. All 60 reservations completed with no remaining capacity.

| Arm | Fits | Visits | Validation scores |
| --- | ---: | ---: | ---: |
| Local only | 18 | 360 | 6 |
| Offline shared | 3 | 180 | 1 |
| Federated | 18 | 360 | 6 |
| Total | 39 | 900 | 13 |

Profiling confirmed six primary and eighteen reconstruction calls, two committed
zeros and six successors. No reserved evaluation. Each of the six global scores
and the one pooled score had average precision 0.855556 and accuracy 0.75 on
this tiny fixture. The JSON keeps each local result separate. Matching summary
metrics do not establish identical parameters, superiority or generalization.

Measured wall 24.122290 s, process CPU 21.8125 s, peak working set 155,729,920
bytes. Logical temporary file lengths peaked at 19,087 bytes during staging.
Each of 18 canonical transfers per direction was 524 bytes, totaling 9,432
bytes each way. No network measurement. Phase seconds including instrumentation
are in the evidence. Preflight combined project size was 331,418,692 bytes
including the environment once. Post-publication sizes accompany the execution
report. No model payloads retained. The ignored 64-byte local spent marker
remains intentionally. No repeat run permitted.

Task 03 requires separate genuine training and validation approval, reviewed
authenticated providers, a compatible M08 genuine authorization boundary,
resource gates and durable recovery controls. No genuine pilot was started.
