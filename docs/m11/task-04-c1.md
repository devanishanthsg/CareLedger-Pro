# M11 Task 04 C1 | Cleveland comparative execution

One authorized batch completed on revision 1ded658ec41e7df064a2b34e29b346fe35b8894c.
The [C1 proposal](plans/C1.json) matched SHA-256
24e189516eab45f082e6b6bb58588ee53eb3a883b8ccbbca466a8e8e65e4cceb.
The supervisor exited successfully. The authorization is consumed.
No retry, historical pilot replay or other batch was executed.

## Protocol and measured counts

Version 11 used heart-minimal-v1, six Float32 features, Float64 binary
logistic SGD, zero initialization, fixed step 0.01, L2 0.001, no weighting
and one epoch per fit. Seeds 123 and 2026 ran sequentially on the same
immutable split (seed 42). The 216 training and 43 validation records were
kept separate. All 44 reserved observations were excluded from supervised use.

One provenance replay recorded seven full fingerprint passes, four additional
heart passes, seven mapping hash inclusions and one mapping load. Stream
starts were one diabetes, three Cleveland and two readmission. Non-heart
streams were provenance only. One training and one validation extraction
produced 259 minimal transformations. The grouped stream counter was absent
at zero. A strict dictionary comparison initially flagged this difference.
A read-only comparison using zero for that absent event matched all limits.

One historical allocation summary read supported two constructions and two
independent rechecks. Seed 7101, equal thirds and 50/30/20, whole predictor
patterns, both classes, 0.02 share and 0.03 prevalence bounds all passed.
Each seed used its own offline pooled model across both scenarios, six
independent local trajectories and two three-round full-participation federations.

| Operation | 123 | 2026 | Total |
| --- | ---: | ---: | ---: |
| Local / centralized / federated fits | 18 / 3 / 18 | 18 / 3 / 18 | 36 / 6 / 36 |
| Fits attempted / completed | 39 / 39 | 39 / 39 | 78 / 78 |
| Training visits | 3240 | 3240 | 6480 |
| Primary / verification aggregations | 6 / 18 | 6 / 18 | 12 / 36 |
| Initial / successor versions | 2 / 6 | 2 / 6 | 4 / 12 |
| Validation scores / visits | 13 / 559 | 13 / 559 | 26 / 1118 |
| Reservations attempted / completed | 60 / 60 | 60 / 60 | 120 / 120 |
| Nested attempted / completed | 24 / 24 | 24 / 24 | 48 / 48 |
| Reserved scores | 0 | 0 | 0 |
| Serialized bytes each direction | 9450 | 9468 | 18918 |

Both ledgers passed checksum, seed binding and zero-remaining checks.
Recovery verified four independent version 0–3 histories and all parent
links. Twelve local and two pooled payloads round-tripped. Including four
final global versions gives 18 finals and 30 logical references with history.
Every retained confusion matrix totaled 43. Verification used no additional
fit, prediction or source replay. The 37,836 serialized bytes exclude
transport overhead and internal checks. Network traffic was not measured.

## Resources and acceptance

Preflight ran 514 tests in 184.465 s, 513 passed and one exhausted matrix
was skipped. Disposable job timeout and memory termination probes passed.
The genuine Windows job took 367.495 s elapsed and 361.734 CPU s. Sampled
process-tree peak was 246,927,360 bytes. Polling can miss short spikes.
Shared preparation used 254.155 s wall and 246.500 CPU s including source
authentication, transformation and allocation. Separate subphase times
were unavailable.

| Seconds | 123 | 2026 |
| --- | ---: | ---: |
| Seed wall / process CPU | 23.317 / 17.781 | 24.527 / 18.719 |
| Local / pooled / federated fit phases | 3.298 / 0.282 / 6.352 | 3.330 / 0.277 / 6.852 |
| Registry initialization | 2.041 | 2.167 |
| Aggregation, verification and publication combined | 9.588 | 10.033 |
| Validation phases | 1.468 | 1.601 |

These phase timings include accounting. Isolated optimizer and publication
substeps and whole-job primary-process CPU were unavailable. Tracked logical
batch peak was 61,208 bytes. Final private growth including the decision was
61,249 bytes. Combined logical storage grew from 331,793,614 to 331,854,863
bytes before documentation. Free space was 68,928,905,216 bytes. Physical
allocation was not measured. Historical pilot storage was counted by metadata
only. Operator-only NTFS access was verified throughout the new inventory.

Criteria 1–5 passed through Git, 64 current and 59 historical source bindings,
supervisor and ACL checks. Criteria 6–22 passed through consumption, measured
preparation, completed ledgers, recovery and resource checks. Criterion 23
was checked by unchanged historical Git content and aggregate storage
reconciliation within the metadata-only scope. Criteria 24–25 require the
subsequent documentation push and direct tip comparison in the execution report.

Average precision was primary, with threshold 0.5 for classification.
Local summaries average three individual scores without ensembling.
Scores remain restricted. The small reused validation population, simulated
sites and predictor-pattern grouping cannot establish patient isolation,
clinical validity, independent performance or significant superiority.
C2 requires separate approval.
