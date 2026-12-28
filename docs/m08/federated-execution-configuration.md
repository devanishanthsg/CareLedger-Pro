# M08 Task 02 | Internal synthetic configuration and restoration

Monish · Nishanth review pending. [Architecture](local-training-architecture.md) and [optimizer audit](global-state-and-optimizer-policy.md) remain the planning baseline. These utilities do no fitting, inference or hospital preparation.

## Two distinct configurations

[Policy.reference(feature)](../../federated_learning/local_training_config.py) selects a frozen, slot-based policy. Version 1 accepts only one local epoch, experiment seed 42 (the Task 01 candidate), unweighted examples and fresh-per-epoch estimators with no carried history. Exact built-in integer types exclude booleans. Rates and penalties must be exact finite Python float candidates. The closed constructor rejects extra fields. [Registry](../m03/feature-registry.json) identity checks bind task, ordered feature fingerprint, revision, dimension and class order via [state.identity](../../machine_learning/models/state.py). Policy fingerprint is SHA-256 of compact, sorted ASCII JSON over dataclass fields.

| Feature | Revision | Width | eta0 | L2 alpha | Carrier epochs |
| --- | ---: | ---: | ---: | ---: | ---: |
| diabetes-expanded-v2 | 2 | 20 | 0.01 | 0.0001 | 10 |
| heart-minimal-v1 | 1 | 6 | 0.01 | 0.001 | 50 |
| heart-expanded-v2 | 2 | 18 | 0.01 | 0.001 | 50 |
| readmission-minimal-v1 | 1 | 13 | 0.001 | 0.001 | 10 |
| readmission-expanded-v2 | 2 | 25 | 0.001 | 0.0001 | 10 |

The [historical validators](../../machine_learning/models/config.py) still require diabetes 1–10 epochs, heart 10 or 50 and readmission 10. The carrier picks the table's historical settings, seed 42 and threshold 0.5 for synthetic compatibility. Its revision 1 bytes contain the original configuration fields and no local execution claims. A different valid historical configuration requires explicit review and is rejected here. One local epoch is a separate instruction. Neither object proves execution. Calling [logistic.train](../../machine_learning/models/logistic.py) directly would use the carrier budget.

A future approved adapter must consume the local policy explicitly, use one fresh SGDClassifier with logistic loss, L2, constant step, fitted intercept, one iteration, external PCG64 ordering, no internal shuffle, averaging or automatic class weights and a single numerical thread. Discard optimizer history after the epoch. No adapter or fit exists in this task.

## Trust and copying

[initialize(policy) and restore(payload, operation, *, trusted)](../../federated_learning/global_state.py) are internal helpers. Initialization delegates to State.zero. A trusted local caller must independently establish the expected Operation including the parent version and exact SHA-256. Never source trusted from the received message. Equality checks every operation field including the full policy. No session authentication, digital signature, replay database, data grant or model correctness guarantee is provided.

Require 1–16,384 bytes and verify SHA-256 before [canonical decoding](../../machine_learning/models/serialization.py). Check binary logistic revision 1, classes [0,1], expected spec, exact config, finite float64 coefficients (1,width) and intercept (1,), then verify re-encoding. State.extract gives copies and State construction owns immutable bytes. Re-encode the independent state as a final check. Only synthetic parameters were used. No extra model format or persistence. Existing M07 dataset scopes and metadata are unchanged.

## Operation identity and seed schedule

[Operation](../../federated_learning/training_identity.py) carries an opaque session (1–64 lowercase ASCII letters, digits or hyphens, starting with a letter), Policy, iid-proxy or quantity-skew, sim-a/b/c, round number, parent version and lowercase 64-hex parent digest. Round and parent version are independent unsigned 32-bit integers validated against the trusted context. policy_id exposes the policy digest. No wire contract.

seed_input encodes a compact ASCII JSON array, no spaces or newline, in this order:

```json
["careledger/m08/order/v1",42,"heart","quantity-skew","sim-b",7,0]
```

The estimator domain substitutes estimator for order. derive_seed takes the first four SHA-256 bytes as an unsigned big-endian integer (0 through 4294967295), suitable for PCG64 and scikit-learn integer random states. The last index covers the same unsigned range for schedule testing. Only index zero is within the execution budget. The two domains separate permutation and estimator purposes. Task, scenario, site, round and epoch distinguish streams. Feature variant is deliberately excluded in both domains to pair aligned M07 cohorts. Session and parent identity are excluded for repeatability across equivalent reruns but remain binding for restoration. No patient inputs, global RNG or Python hash. Finite seeds can collide. Check planned streams before future experiments and stop for review on unintended collisions. See [known answers](global-restoration-verification.json).
