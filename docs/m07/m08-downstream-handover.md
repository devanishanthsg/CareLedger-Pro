# M07 to M08 | Local training engineering handover

Monish owns implementation. Nishanth review and scientific approval remain pending. This document proposes a sequence only. No training or aggregation is authorized.

## Existing interfaces and limits

[Preparation](../../federated_learning/scoped_dataset.py) exposes verify_training(*, approved=False) for restricted verification only. This flag is an operator opt-in. It grants no identity or data authority. Never pass raw paths or client callbacks from a coordinator. The trusted code uses [M02](../../machine_learning/preprocessing/boundaries.py) VerifiedPartitions(root), binding(study), supervised(binding, "training", inputs) or the grouped_training(binding, inputs) context for readmission. Exhaust and verify all streams and require successful context exit before use. Discard partial work. Never join iterator-local tokens across calls.

Private helpers _buffers, _membership and _visit implement sequential preparation, checked allocation and local lifetime. The [allocator](../../federated_learning/partitioning.py) provides allocate, verify and authenticate. [Task 03](../../federated_learning/training_population_allocation.py) supplies _metadata and _audit. Preserve original predictor-pattern equality for diabetes and heart and whole patient groups for readmission. No persistent hospital dataset exists. Shared feature variants require identical row positions and labels. Future reconstruction needs new authorization. Historical aggregate agreement cannot recover exact membership.

[HospitalClient(site)](../../federated_learning/hospital_client.py) accepts sim-a/b/c. Only the trusted issuer calls _prepare. A ready client requires its exact issued Scope for dataset(scope, partition="training"). Scope includes the feature digest, revision, width, count and population. metadata() returns site and state plus ready scenario, task, feature and revision. Never forward Scope, client references, labels, data paths or counts. close() invalidates handles even on failure. Release arrays explicitly because existing views can survive closure. All private attributes assume trusted, sequential Python execution.

| Registry ID | Revision | Width |
| --- | ---: | ---: |
| diabetes-expanded-v2 | 2 | 20 |
| heart-minimal-v1 | 1 | 6 |
| heart-expanded-v2 | 2 | 18 |
| readmission-minimal-v1 | 1 | 13 |
| readmission-expanded-v2 | 2 | 25 |

Use [state.identity(spec)](../../machine_learning/models/state.py) and the frozen [registry](../m03/feature-registry.json). Operation version 1, class order [0,1], finite float32 X of shape (n,width), uint8 y of shape (n,), finite float64 coefficients (1,width) and intercept (1,). [Serialization](../../machine_learning/models/serialization.py) uses dumps(state), loads(data, expected) and fingerprint(state), revision 1 canonical JSON, SHA-256 and a 16,384-byte limit. Verify sender authority separately.

## Proposed future sequence

1. Receive the authorized common starting state for a single task, feature, scenario and round. Keep centralized models as research baselines.
2. Verify task, registry digest and feature identity before any local data access.
3. Check revision, dimensions, numerical validity, configuration and expected parent identity.
4. Obtain an approved reconstructed local scope and validate the aligned training arrays.
5. Create independent local parameters through State(spec, cfg, coef, intercept) with defensive copies. State.zero(spec, cfg) is available for an approved initial round. state.check(spec) and state.extract() validate and copy.
6. Only after separate approval call [logistic.train(spec, initial, x, y, *, sample_weight=None)](../../machine_learning/models/logistic.py) under the agreed budget.
7. Validate the returned State before producing the approved update representation. Never mix diseases, feature variants, scenarios or rounds.
8. Record only authorized status, actual passes and resource usage. A future weighted aggregation needs an approved observation count.
9. Close in finally and release arrays, parameters and operation-local references. Discard failed outputs.

## Open decision register

All rows require review by Monish and Nishanth. Science means joint experimental approval, engineering means implementation review and G03 means joint communication-contract approval. No row is approved by this handover.

| ID | Current behavior and question | Proposal and scientific implication | Approval | Future acceptance test |
| --- | --- | --- | --- | --- |
| A | Zero state exists. Which common start? | Prefer an independent common zero baseline to avoid central pretraining advantage. | Science | Every client begins with equal bytes and independent storage. |
| B | Binary logistic SGD exists. Reuse? | Compare reuse against a fixed synthetic reference to isolate federation effects. | Engineering, science | Match reference parameters under the same ordering. |
| C | Explicit initial arrays supported. Can arbitrary compatible states resume safely? | Validate nonzero parent and configuration before restoration to preserve continuity. | Engineering | Round-trip nonzero state and reject wrong width or digest. |
| D | Fresh estimator per epoch, epoch numbering restarts per call. Carry optimizer state? | Document resets explicitly. Momentum or schedule carryover changes trajectories. | Science | Compare split calls with documented restart semantics. |
| E | Diabetes allows 1–10 epochs, heart 10 or 50, readmission 10. Which budget? | Preregister local exposure and count actual passes to control drift. | Science | Reject unsupported schedules and reconcile example counts. |
| F | Config constrains eta0 and alpha. Which settings? | Freeze comparable policies before outcomes are seen to limit selection bias. | Science | Reject unapproved rates and penalties. |
| G | epoch_order uses config seed, epoch and size. How vary by site? | Review a deterministic site and round schedule within allowed seeds. Correlated shuffling can affect comparisons. | Science, engineering | Replay known orders and check independence from call ordering. |
| H | Optional weights must equal balanced_weights(y)[y]. Which objective? | Keep unweighted reference separate. Local balancing alters pooled risk. | Science | Verify exact allowed weights and reject arbitrary vectors. |
| I | Both classes required. What if absent? | Fail closed pending participation policy. Exclusion changes the sampled population. | Science, G03 | Reject single-class input without releasing an update. |
| J | Small heart sites pass structural checks. Is support sufficient? | Predefine support and uncertainty reporting. Small sites increase variance. | Science | Exercise sparse synthetic sites and disclose uncertainty limits. |
| K | State checks finite values. What about abnormal updates? | Reject invalid updates before release to avoid downstream contamination. | Engineering, G03 | Reject NaN, infinity and wrong shapes. |
| L | No distributed timeout. How record failures? | Approve bounded deadlines and coarse errors. Dropout can bias estimates. | G03, science | Simulate timeout, prevent partial release and check logs. |
| M | Local scope knows count. Metadata omits it. How weight? | Use authorized training observations for FedAvg. Group weighting changes the estimand. Suppress until approved. | G03, privacy, science | Differentiate encounter and patient counts without public disclosure. |
| N | Serialization covers full state. Delta or full state? | Bind canonical representation to parent identity to avoid version ambiguity. | G03, engineering | Reject malformed, oversized or incompatible payloads. |
| O | Reconstruction is opt-in and temporary. What lifetime? | Require fresh authorization and scoped cleanup to control leakage and cohort drift. | Privacy, engineering | Reject stale handles and discard incomplete preparation. |
| P | No round envelope. How link versions? | Approve unique parent, scenario, round and site linkage before coordination. Replay can distort results. | G03 | Reject stale, duplicated and cross-context submissions. |

## Scientific boundaries

Local simulation does not demonstrate a real hospital network. Pattern isolation cannot establish patient identity. Quantity skew does not establish statistical distribution shift. Label skew remains deferred. Report optimizer settings, examples processed, participation and communication separately. Both historical readmission states detected only 5 of 1,436 validation positives. Allocation success establishes no clinical validity. Keep final testing sealed. See [M06 limitations](../m06/downstream-handover.md) and [contract corrections](../../contracts/corrections-register.md).
