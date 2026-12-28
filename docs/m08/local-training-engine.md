# M08 | Synthetic hospital-local SGD

[train_local](../../federated_learning/local_training.py) accepts client, scope, payload and operation with keyword-only trusted, budget, synthetic, deadline and cancelled. Default authorization is denied. A trusted sequential issuer must supply an independently established [Operation](../../federated_learning/training_identity.py), its own shared Budget, and synthetic=True. Authority is local and provisional. Code in the same Python process must be trusted. The flag cannot attest the origin of arbitrary in-memory inputs.

## Before fitting

Compare both operations including session, hospital, scenario, policy, parent version and digest. Check ready [HospitalClient](../../federated_learning/hospital_client.py), synthetic population, M02 versions and exact feature identity, revision, digest, site and width. [Restore](../../federated_learning/global_state.py) checks parent bytes against the independent expectation before client.dataset enforces exact issued Scope identity and training-only access. Require a finite two-dimensional float32 matrix, one-dimensional uint8 labels containing both classes and matching count from 1 to 60. Never accept genuine preparation through this entry point.

## One epoch

The existing [pooled optimizer](../../machine_learning/models/logistic.py) loops over the historical carrier's epoch count. This isolated adapter takes the validated [one-epoch policy](federated-execution-configuration.md) instead. Carrier restrictions and revision 1 bytes retain historical meaning. One fresh SGDClassifier uses log_loss, constant step, L2, intercept, max_iter=1, tol=None, no internal shuffling, warm start, averaging, early stopping or class/sample weighting. Use one job and limit numerical thread pools to one. No history is transferred between estimators.

Use Task 02 order and estimator seeds for epoch zero. PCG64 externally permutes both arrays. Supply a local C-order float64 matrix and copied labels. Pass both extracted float64 arrays explicitly via coef_init and intercept_init. Require n_iter_ equal to one, t_ equal to count plus one and classes [0,1]. This establishes logical visits, not a count of low-level arithmetic operations.

## Completion and failure

A frozen Result contains the operation, complete independent State, SHA-256, internal observation count and elapsed seconds. Epochs and visits are derived from the validated policy and count. Parent and policy identity remain on the operation. The state constructor checks shapes and finite values. Round-trip through bounded canonical serialization, verify parent bytes and digest and recheck the live handle before release. No duplicate payload buffer in Result. Keep results local. Coordinator metadata remains unchanged. Integrity checks do not establish honesty, scientific validity, production authentication or replay prevention.

One shared ledger reserves each fit immediately before invocation. At most two attempts per feature/scenario/site and 60 attempts or 1,200 reserved visits per ledger. A rejected reservation invokes no estimator fit. Failed attempts consume their reservation. Completed counts refer to confirmed optimizer passes even if a later check suppresses release. Partial progress is unknown. The operator must enforce the overall budget across processes. Never reset the ledger to retry.

Failures raise without returning partial parameters. Check cooperative cancellation and the absolute monotonic deadline before fitting, after the native call and before release. Native termination is not guaranteed. Caller closes each client in finally. Returned views may outlive closure. Clinical data, parameters and membership must stay out of diagnostics. No FedAvg or external contract is defined.
