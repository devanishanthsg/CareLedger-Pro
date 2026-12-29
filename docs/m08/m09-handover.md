# M08 → M09 | Local result handover

Monish · review with Nishanth required before integration. This is an internal design specification. No aggregation or transport has been implemented here.

## What the caller receives

[train_local](../../federated_learning/local_training.py) accepts a ready HospitalClient, its exact live Scope, canonical parent payload and Operation. The issuer supplies an independently trusted operation, budget and execution mode, optionally a deadline and cancellation signal. It closes the client. A successful return is a frozen Result. Exceptions supply no contribution. There is no wire status, signed envelope or unique attempt ID.

| Existing field | Meaning and use |
| --- | --- |
| operation.session, round_number, site, scenario | Local run identity, independent round index, simulated contributor and allocation regime |
| operation.parent_version, parent_sha256 | Registry version candidate and SHA-256 of the exact canonical parent bytes. Version and round are separate unsigned 32-bit integers |
| operation.policy | task, feature, revision, feature_sha256, version, experiment_seed, local_epochs, eta0, alpha, weighting and lifecycle |
| operation.policy_id | Digest of the complete execution policy. Compare against the approved policy independently of State.config |
| state | Complete fitted State with spec and carrier config. State.extract() returns coefficient and intercept copies in that order |
| update_sha256 | SHA-256 of serialization.dumps(state). Covers state bytes only. Does not bind the operation, contributor or count |
| observations, epochs, visits | Local example count, policy local_epochs and derived observations × epochs |
| elapsed_seconds | Local elapsed time only. Exclude from weighting |

See the [policy matrix](federated-execution-configuration.md) and [closure](module-closure-report.md) for exact settings. Use Policy.reference(feature), carrier(policy) and state.identity(spec) to resolve canonical expectations. Binary logistic revision 1 uses ordered finite float64 arrays (1,d) and (1,), classes [0,1]. Revision 1 local UTF-8 JSON is bounded to 16 KiB and encodes binary64 values as big-endian hex. Require canonical re-encoding. No estimator history travels with the state.

## Proposed admission checks for M09 and the backend

1. Freeze the authorized roster, session, task, scenario, feature order and preprocessing digest, round, parent version and independently trusted parent fingerprint. Require a common compatible parent across all sites. Reject stale versions even if bytes happen to match.
2. Authenticate the submitter outside M08. Bind the logical operation above to a durable execution ID, outcome, count and payload digest. Require confirmed successful completion. Reject missing, failed, partial, cancelled and unauthorized attempts. Deduplicate by session, round and authorized site within the frozen task. Retries must never add weight. Flag conflicting retries.
3. Revalidate each result at the boundary. Result construction alone does not enforce validity. Reject mixed tasks, feature profiles, revisions, policies, carrier configurations, class order, malformed bytes, wrong dimensions, non-finite values and inconsistent digests. Check the local update against its own digest. global_state.restore validates a parent and must not be used to compare a changed update to the parent digest.
4. Reconcile observations with an independently authorized cohort summary. Require a positive bounded integer, excluding booleans, missing counts and counts outside the cohort. Check epochs, visit arithmetic and agreed privacy rules before exposing counts. Never accept self-reported counts alone.
5. Freeze accepted contributions before computation. A missing or failed site contributes no zero model. Stop pending an approved quorum and recovery decision. Preserve the accepted manifest across retries.

## Proposed numerical rule

For accepted compatible **full states**, apply the following to both coefficients and intercepts in the same coordinate order.

`w_global = sum(n_i * w_i) / sum(n_i)`

Here w_i is a hospital-local state and n_i is its verified eligible training example count. Require a positive total. Use each count once. Visits describe work and can exceed examples when epochs increase. Multiplying weights by epochs would change the objective. Readmission examples are encounters, potentially correlated within patients. Never mix full states with deltas. A future delta protocol would need an explicit representation and addition of the weighted change to the shared parent exactly once.

## G03 review with Nishanth

The [proposed registry](../../contracts/contract-registry.md) gives interface roles only. The full G03-N report, executable schemas and golden vectors are absent from this checkout. All Python names above are provisional for transport.

| Contracts | Conceptual fit | Joint decision still needed |
| --- | --- | --- |
| C06/C08/C12 | Policy and feature identity | Distribute and authenticate the ordered preprocessing specification, including mismatch handling |
| C07/C14 | Session, round and parent reference | Map local identifiers to authorized lifecycle and registry versions |
| C09/C10 | Full state, update digest and site | Local JSON has no verified CLM1 conversion. Agree on encoding, digest domain, signed contributor identity, count evidence, execution ID and outcome |
| C11/C25 | Retry handling | Persist idempotency keys, request fingerprints and original outcomes |
| C13 | Compatible states and counts | Agree on frozen roster, quorum, precision, deterministic order, rejection and recovery behavior |

Keep all [six corrections](../../contracts/corrections-register.md) open. In particular, resolve disablement after freeze, CJ1 interoperability and trusted RPC limits independently. Local inference is outside this handover. Simulation IDs provide no backend authentication or cryptographic hospital identity. A trusted digest checks integrity only. It cannot establish honest training or correctness. Updates and counts may disclose information even without raw records.
