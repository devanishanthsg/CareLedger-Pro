# M10 | Proposed model lifecycle

## Version zero

Authorize one immutable session configuration before initialization. Resolve [Policy.reference(feature) and carrier(policy)](../../federated_learning/local_training_config.py) against the [M03 registry](../m03/feature-registry.json). Require exact feature order, revision, digest, model type and configuration. The registry includes diabetes-minimal-v1, which the local execution policy excludes.

| Task | Profile | Revision | Coefficients | Carrier | Carrier epochs | eta0 | L2 alpha |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: |
| diabetes | diabetes-expanded-v2 | 2 | (1,20) | Config | 10 | 0.01 | 0.0001 |
| heart | heart-minimal-v1 | 1 | (1,6) | HeartConfig | 50 | 0.01 | 0.001 |
| heart | heart-expanded-v2 | 2 | (1,18) | HeartConfig | 50 | 0.01 | 0.001 |
| readmission | readmission-minimal-v1 | 1 | (1,13) | ReadmissionConfig | 10 | 0.001 | 0.001 |
| readmission | readmission-expanded-v2 | 2 | (1,25) | ReadmissionConfig | 10 | 0.001 | 0.0001 |

Use M08 [initialize(policy)](../../federated_learning/global_state.py) for zero coefficients and intercept (1,). Binary logistic revision 1 uses finite float64 and classes [0,1]. Carrier seed 42 and threshold 0.5 are configuration metadata. Policy v1 specifies experiment seed 42, one local epoch, unweighted examples and fresh-per-epoch execution. No optimization is involved in initialization.

Check State.check, canonical serialization, independent decode and exact re-encoding. Record SHA-256 of those exact bytes with the resolved lineage at version 0, without a parent, producing round or contribution manifest. Require proof of a new authorized lineage. A missing head in an existing store is a recovery incident. Repeated identical initialization returns the existing zero record without moving a later head. Reject a different origin. Initialization and engineering publication grant no evaluation, research-use or clinical approval.

## Separate identities

Use the canonical document rules in the [integrity specification](artifact-and-integrity-specification.md). The names below are provisional local fields.

| Identity | Proposed key and invariant |
| --- | --- |
| Lineage | SHA-256 of a careledger-lineage-v1 document containing unique authorized session, scenario, task, feature, revision, feature_sha256, policy_id, carrier identity, serialization revision and aggregation policy. Persist and verify the full tuple. Reject reuse of a session for a changed configuration |
| Version | (lineage ID, unsigned version). Each successor records parent version, parent content fingerprint and parent version-record digest. Never alias versions by payload |
| Content | SHA-256 of canonical model bytes. Equal bytes may recur at different versions or sessions |
| Round | Session, scenario and round_number from Operation, plus a future backend attempt ID where available. Resolve an attempt uniquely or reject ambiguity |
| Provenance | Separate digest of the exact admitted contribution manifest |
| Candidate | Digest of a careledger-candidate-v1 document binding lineage, round identity, parent version and digest, candidate content fingerprint, aggregation policy and provenance digest. This is proposed metadata outside the existing Candidate |

M08 Operation also carries site and policy. Session, round and parent must match independent expectations. Round and parent_version are separately validated uint32 values. Increment the current model version exactly once per accepted transition, never infer it from round_number. Reject overflow. For a future N02-bound lineage apply its stricter version range 0–65535 and result/round equality at the adapter. Never silently renumber incompatible rounds.

## Candidate admission and evidence custody

The [M09 Candidate](../../federated_learning/aggregation.py) has the following actual fields.

- policy binds task, feature and execution configuration. Resolve the expected carrier independently.
- session, scenario, round_number, parent_version and parent_sha256 establish scope.
- sites, total and weights describe ordered accepted contributors and normalized influence.
- payload and fingerprint hold canonical bytes and their content hash.
- aggregation_policy must be m09-full-sample-v1. verified is a local status claim only.

1. Require explicit authority to advance the existing lineage and an eligible current head. Freeze independently supplied N08 expectations, authenticated contributor mappings and the original Contribution batch. Preserve a single restricted immutable copy of each original envelope and canonical local state, or exact pinned references with validated digests. Hold these stable through the decision. Do not reconstruct counts from weights.
2. Obtain a fresh [Admission](../../federated_learning/admission.py) with admit(trusted, original). If an earlier snapshot is supplied require revalidate(trusted, original, snapshot). Reject missing originals, mismatched participants, counts, operations, schema, policy, parent or quorum. Bind the provenance document to these fresh entries.
3. Invoke [verify_candidate(candidate, trusted, original, *, snapshot=None)](../../federated_learning/candidate_verification.py) with the fresh snapshot as the keyword argument. Require True. Reject exceptions. Check the canonical candidate against the expected lineage and manifest. Recompute the transition identity. The verifier checks consistency via the existing engine. It cannot establish honest inputs.
4. Keep original evidence accessible for authorized replay verification under agreed retention. Retain only needed restricted references after finalization. If originals expire, report that fresh contribution verification is unavailable. A stored digest alone cannot restore that capability.

## State transitions and retries

An authorized empty lineage may enter initialized staging, verify and publish zero. A temporary candidate may enter verified staging only after all checks. Reconcile its parent and lineage before accepting the next staged version. Only the atomic head switch makes the local version visible. Verified retrieval may then feed compatible M08 restoration. A rejected or unverified candidate cannot advance the head.

Use the logical transition slot (lineage, parent version, next version). Bind a durable request ID to the canonical request identity. After authorization, check committed history for a prior outcome before treating a retry as stale. An exact replay of an already committed transition returns its original version and never moves the head. A different candidate, round, submission history or manifest targeting that slot conflicts even if the model bytes agree. Reusing a request ID with different content conflicts. A new request against a stale parent fails.

For a new transition recheck authority, frozen evidence, head version and digest immediately before publication. Refuse gaps, competing successors and mutation in place. Future MySQL integration must atomically compare and advance the same parent, enforce unique transition and request outcomes, and keep unconfirmed results unavailable through the ledger gates. No filesystem operation alone provides these database guarantees.
