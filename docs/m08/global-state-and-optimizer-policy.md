# Common state and optimizer policy

## Audit of retained choices

The [M06 inventory](../m06/integrated-verification-evidence.json) records the five retained configurations below. All use seed 42 and decision threshold 0.5. These figures describe historical research, without loading any model.

| Context | Epochs | Constant eta0 | L2 alpha |
| --- | ---: | ---: | ---: |
| diabetes-expanded-v2 | 10 | 0.01 | 0.0001 |
| heart-minimal-v1 | 50 | 0.01 | 0.001 |
| heart-expanded-v2 | 50 | 0.01 | 0.001 |
| readmission-minimal-v1 | 10 | 0.001 | 0.001 |
| readmission-expanded-v2 | 10 | 0.001 | 0.0001 |

[Config](../../machine_learning/models/config.py) permits diabetes 1–10 epochs and a finite threshold strictly between zero and one. HeartConfig accepts 10 or 50 and ReadmissionConfig exactly 10, both threshold 0.5. All restrict seeds to 42, 123 or 2026, eta0 to 0.001 or 0.01 and alpha to 0.0001 or 0.001. Preserve these validators.

## Initialization and restoration recommendation

Zero coefficients and intercept give one reproducible neutral start without a parameter draw. A zero start does not encode prevalence, so early updates may be sensitive to imbalance. Logistic regression has no hidden-unit symmetry requiring random initialization. Deterministic random starts could probe sensitivity but require an extra seed, scale and paired runs. A centralized warm start may accelerate fitting but imports pooled information and confounds a comparison of distributed access. Keep retained states independent. Use zeros only at initial round, then the exact authorized common parent within each compatible cohort.

[State](../../machine_learning/models/state.py) stores validated arrays as immutable bytes. Construction copies input data. extract returns fresh arrays. The [optimizer](../../machine_learning/models/logistic.py) accepts arbitrary compatible finite initial parameters via State. It extracts both arrays for coef_init and intercept_init. It never calls zero internally. Repeated calls are possible with the prior output, but only parameters and config survive.

Proposed restoration accepts authorized parent bytes, trusted expected digest and version, expected spec and approved operation policy. Check size before parsing, compare SHA-256 against independently authorized metadata, then use [loads(data, expected)](../../machine_learning/models/serialization.py). Reject duplicate keys, unknown metadata, wrong class order, incompatible config and noncanonical bytes. Verify every [compatibility gate](local-training-architecture.md), check the expected configuration explicitly and rebuild each local State from separate extracted arrays. Require identical initial bytes before training and unchanged parent bytes afterward. Test nonzero bias and coefficients, malformed shapes and alias attempts using synthetic fixtures first.

[Diabetes restore(path, expected)](../../machine_learning/experiments/diabetes_artifact.py), [heart verify(root, manifest)](../../machine_learning/experiments/heart_artifact.py) and [readmission verify(root, manifest)](../../machine_learning/experiments/readmission_artifact.py) concern historical artifacts. They are not round authorization mechanisms. Do not invoke them for live local restoration.

## Existing numerical semantics

train converts finite float32 input to C-order float64. Labels must be aligned integer arrays with unique [0,1]. balanced_weights computes n/(2 n_class). Supplied weights must be finite float64 of label shape and exactly match those balanced weights indexed by y. No arbitrary weighting is supported.

For each zero-based epoch, epoch_order uses NumPy SeedSequence([config.seed, 0, 0, epoch]) and PCG64 permutation. No site or round participates. Each call starts at zero. Each epoch constructs a new SGDClassifier with binary log loss, L2 penalty scaled by alpha, constant eta0, fitted intercept, max_iter=1 and tol=None. Averaging, internal shuffle, warm start, automatic class weighting and early stopping are off. Random state is the configured seed. One job and a thread limit of one are requested. The code checks classes, n_iter_ equal to one and t_ equal to n+1. A fresh State receives the result.

| Lifetime | Consequence |
| --- | --- |
| Reset once at round start | Restore common parameters with no site history. Later epochs could still share optimizer counters |
| Fresh estimator each epoch | Current behavior. Counters reset and parameters carry forward. Explicit permutations govern order |
| Persistent within a round | May preserve counters, schedules or averaging across epochs. Different numerical path needs a controlled comparison |
| Persistent across rounds | Site history can survive a new parent, increasing storage and complicating dropout, replay and fairness |

Constant steps and no averaging remove some differences, but do not prove equivalence to uninterrupted SGD. Recommend fresh per-epoch estimators and no cross-round optimizer state, with one epoch initially. Any continuous strategy needs distinct approval.

## Separate proposed policy

Keep revision 1 as the candidate full-state carrier with a fixed valid task-specific config agreed per cohort. Bind a separate immutable execution policy to task, feature digest, parent identity, numerical requirements, epochs, eta0, alpha, seed schedule, weighting and restart rule. Require carrier and policy agreement on objective, eta0, alpha and threshold. Explicitly distinguish historical carrier seed and epochs from local ordering and pass budget. Never serialize an unsupported config or pretend that calling train enforces the separate policy. Heart and readmission cannot run a single epoch through that call. Task 02 must prove the separation is unambiguous before Task 03 adapts epoch execution outside historical code. If representation cannot be agreed, stop for integration review. No new revision authorized.

For comparative work propose freezing the historical eta0 and alpha pair per context across methods as a low-cost reference. They control step and shrinkage, independent of initial coefficient values. Historical selection may favor centralized data and repeated local steps may drift. Require explicit approval and report selection history. No tuning against outcomes. See [experiment protocol](scientific-experiment-protocol.md).
