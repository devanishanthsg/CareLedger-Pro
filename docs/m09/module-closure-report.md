# M09 | Federated Averaging closure

Engineering implementation complete, 5/5 tasks. Monish owns implementation. Nishanth's independent review remains pending. This closes local synthetic engineering scope only.

## Publication history

| Task | Git reference | Evidence |
| --- | --- | --- |
| [01 Architecture](task-01-implementation-report.md) | 2a27ffb | Five supported profiles, scientific rule, quorum design and 25 planned numerical cases |
| [02 Admission](task-02-implementation-report.md) | e7ef4b7 | 31 scenarios covering trust, compatibility, immutability and failure handling |
| [03 Numerical engine](task-03-implementation-report.md) | fb0e10d | 33 numerical scenarios including extreme values and the corrected independent reference |
| [04 Integrity](task-04-implementation-report.md) | d786185 | Tamper rejection, 435 historical tests with 434 passes and one skip, 20 synthetic combinations |
| [05 Closure](task-05-implementation-report.md) | This publication | 437 tests with 436 passes and one skip, historical audit and [M10 handover](m10-handover.md) |

The [verification manifest](module-verification-manifest.json) records full publication IDs and SHA-256 fingerprints. M08 supplies trusted operations, frozen policies, full local results and canonical model restoration. M07 supplies simulated site ordering. M03–M06 supply ordered features and binary logistic carriers.

## Verified architecture

[admit](contribution-admission.md) validates a trusted Context of Expected operations and eligible counts independently of each Contribution. Check session, scenario, round, parent version and digest, feature order, policy, carrier, completed full-state status, epochs and visits. Require strict positive integer observations and a combined maximum of 2^53 − 1. Reject any invalid item, duplicate site or repeated operation with AdmissionError. Full expected participation is the default. Authorized partial participation still needs at least two distinct valid sites. Admission holds detached Accepted canonical snapshots in sim-a, sim-b, sim-c order. revalidate reconstructs from the original evidence.

[aggregate](numerical-aggregation.md) admits or revalidates and computes w_global = sum(n_i × w_i) / sum(n_i) for every coefficient and the intercept. Only eligible counts determine weights. Visits, duration, optimizer metadata and absent sites supply no additional weight. _coordinate scales by maximum absolute magnitude and uses math.fsum. _rounded_mean checks every nonconstant coordinate using aligned integer ratios and one final division. Require weight sum within 1e-15 of unity, finite values, exact contributor bounds and canonical positive zero. Identical states retain their bytes. Frozen Candidate stores canonical bytes and lineage. Candidate.state() returns an independent decoded state.

[verify_candidate](candidate-verification.md) checks structure, trusted expectations, original submissions and optional snapshot. It reconstructs through the production engine, checks canonical bytes and fingerprint and compares metadata with strict types. A success flag alone is insufficient. Tamper tests reject rehashed substitutions and metadata changes with fixed diagnostics. Same-engine reconstruction checks consistency. Separate Fraction tests provide mathematical evidence.

## Historical correction

The first Task 03 run stopped after 177 tests with a failed subnormal reference comparison. The exact result 1.5 × 2^-1074 lies between representable values. Nearest-even gives 2 × 2^-1074. The engine already returned that value. The test now distinguishes exact rational results from binary64 rounding, checks exact nearest-even lattice values and a half-unit error bound below the smallest normal, and verifies analytical signed midpoints, zero and normal-boundary cases. General relative tolerance 1e-12 and absolute tolerance 1e-14 × coordinate scale remain unchanged. The corrected targeted run passed 14 tests. Full discovery then passed 427 with one skip.

## Retained Task 04 evidence

All states use finite float64 coefficients, intercept (1,), classes [0,1], binary logistic revision 1 and the existing 16 KiB canonical limit. Exact registered feature identity is mandatory. Diabetes minimal has no M08 execution policy.

| Profile | Coefficient shape | Bytes per model | Cases passed |
| --- | --- | ---: | ---: |
| diabetes-expanded-v2 | (1,20) | 798 | 4 |
| heart-minimal-v1 | (1,6) | 524 | 4 |
| heart-expanded-v2 | (1,18) | 754 | 4 |
| readmission-minimal-v1 | (1,13) | 670 | 4 |
| readmission-expanded-v2 | (1,25) | 899 | 4 |

The [historical JSON](synthetic-verification-results.json) covers full A/B/C counts 20/20/20 and 50/30/20, plus authorized A/C pairs 25/25 and 80/20. Absent B had a fixture expectation of 10 excluded from both totals. Two submission orders per combination yielded 40 primary calls, 40 verifications with one reconstruction each, 20 rational reference batches and 20 identical pairs. All matched the independently rounded reference. Task 05 checked retained flags, counts, timings and the published runner without repeating the experiment.

| Historical operation | Total seconds | Mean milliseconds |
| --- | ---: | ---: |
| Primary aggregation | 2.277512 | 56.94 |
| Verification including reconstruction | 4.248918 | 106.22 |
| Reference batch | 0.006825 | 0.34 |

Complete sequential matrix wall time was 7.828635 s including setup and comparisons. Process CPU time of 7.671875 s overlaps elapsed time. Windows process peak was 155,021,312 bytes (147.84 MiB) including imports. The 40 primary payloads totaled 29,160 bytes. Application envelopes, authentication metadata, transport and end-to-end traffic were unmeasured. No real-world throughput inference follows.

## Limits and peer review

No genuine aggregation, performance evaluation or clinical claim. Partial participation can bias results. Sample weighting can concentrate influence and repeated encounters are correlated. Trusted input custody, authenticated identities, independent counts and durable replay protection require backend integration. Distinct batches may produce identical state bytes. Hashing cannot prove honest training. No differential privacy, secure aggregation, Byzantine tolerance or complete poisoning defense is provided.

- [ ] Check publication digests, retained evidence and exhausted budgets without replay.
- [ ] Review admission, cohort counts, partial quorum and common parent enforcement.
- [ ] Review exact arithmetic, subnormal correction, independent oracle and deterministic bytes.
- [ ] Review candidate tampering, state-only hash scope and disclosure limits.
- [ ] Agree jointly on G03, N08 orchestration, N12 integrity, contribution provenance and M10 publication authority.
