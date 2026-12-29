# M08 | Local Training Engine closure

Engineering scope complete, 5/5 tasks. Monish owns implementation. Nishanth's independent review and joint scientific and contract approvals remain pending.

## Evidence by task

| Task | Publication | Evidence |
| --- | --- | --- |
| [01 Architecture](task-01-planning-report.md) | c4c6ef1 | M07 baseline and dependency audit, restoration design, experiment and risk decisions. 378 passes |
| [02 Restoration](task-02-implementation-report.md) | b5dfb67 | Five zero and five nonzero synthetic parents, 15 independent local copies, fixed seed vectors and parser rejection. 386 passes |
| [03 Local SGD](task-03-implementation-report.md) | 228e06f | 391 passes with authorized matrix. Five profiles × two scenarios × three sites × two repetitions. 60 fits, 1,200 visits, 30 identical pairs. Matrix wall 6.999 s, CPU 6.797 s, process peak 158,195,712 bytes |
| [04 Genuine check](task-04-implementation-report.md) | 56fd3d7 | 397 passes and one skip. One authorized Hospital A heart-minimal-v1 iid-proxy epoch succeeded with the exact approved visit count. Receipt consumed |
| [05 Integrated review](task-05-implementation-report.md) | This publication | 398 passes and one skip. Five-profile non-fitting result fixture, immutable evidence checks and [handover](m09-handover.md) |

The [manifest](module-verification-manifest.json) records full historical revisions. The first four rows summarize historical evidence. Both experiment budgets remain spent.

## Compatibility and operating limits

M01 provenance, M02 eligibility M02-04.1 and split M02-05.1, the M03 ordered registry, M04–M06 binary logistic carriers and M07 scoped training clients underpin M08. Existing Python, NumPy, scikit-learn and threadpoolctl suffice. No new dependencies.

| Task and eligible reference profiles | Coefficient shape | Carrier | Evidence and limitations |
| --- | --- | --- | --- |
| Diabetes · diabetes-expanded-v2 | (1,20) | Config | Synthetic only. Minimal diabetes is outside the local policy. Predictor-pattern grouping cannot guarantee independent patients |
| Heart · heart-minimal-v1, heart-expanded-v2 | (1,6), (1,18) | HeartConfig | Both synthetic. Only the minimal profile had the single genuine check. Small simulated cohorts and pattern grouping limit inference |
| Readmission · readmission-minimal-v1, readmission-expanded-v2 | (1,13), (1,25) | ReadmissionConfig | Synthetic only. Preserve whole patient groups. Encounter counts can overrepresent frequent users |

All use finite float64 full State parameters, intercept (1,), classes [0,1], ordered float32 features and uint8 labels with both classes. Match exact registered transforms, revision, width and feature digest. No site-specific refitting of preprocessing. Use initialize for the canonical zero parent or restore an approved common parent with independent trusted identity. Consult the [configuration table](federated-execution-configuration.md) for carrier epochs and rates. None of these profiles currently grants a new genuine training run.

The local engine checks operation equality, live scope, dimensions and training partition. External PCG64 ordering and estimator seeds use distinct SHA-256 domains with seed 42, task, scenario, site, round and epoch. Aligned variants deliberately share seeds. One fresh unweighted logistic SGD epoch uses constant step, L2 and one numerical thread. The engine checks optimizer counters, canonical output and unchanged parent before returning. Deadlines are cooperative. Exceptions invalidate the contribution.

Synthetic execution requires explicit opt-in and the exact Budget, at most 60 examples per scope, two uses per cell, 60 attempts and 1,200 reserved visits per ledger. The trusted driver owns that ledger. It is not a persistent experiment authorization service. The separate genuine permit binds a verified client, scope and operation. Exclusive receipt creation and synchronization precede fitting. Failure consumes the attempt. This assumes trusted code and intact restricted storage.

## Performance and review

Historical Task 04 took 444.754 s elapsed including authentication and preparation, 226.938 s process CPU and 0.068 s inside the local call. Peak process working set was 195.93 MiB. CPU and elapsed overlap. Local time is nested. Future profiling could separate source verification, allocation, transforms and optimization. Consider reuse of immutable registry metadata only with digest checks and invalidation on version changes. Preserve source authentication and partition checks. No full-round performance projection is justified.

Historical combined storage was 330,906,169 bytes including the environment. Task 05 added bounded text and test code only. No clinical validation, privacy guarantee, decentralized identity or cross-site performance evidence follows.

## Peer review checklist

- [ ] Reconcile immutable source hashes and historical matrix totals without replay.
- [ ] Check carrier versus local epochs, seed pairing, parent copies and feature order.
- [ ] Review site scope, receipt access, failure consumption and concurrency tests.
- [ ] Confirm genuine evidence limitations, count privacy and spent budgets.
- [ ] Agree with Monish on G03 identity, encoding, idempotency, quorum and recovery before integration.
