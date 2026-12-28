# M08 | Local training architecture

Monish · Nishanth review pending. Inventory at M07 completion. Everything beyond the existing interfaces below is proposed. No training service or public contract exists here.

```mermaid
flowchart TD
  P[Authorized common parent] --> V[Validate identity and copy parameters]
  F[Frozen outer training] --> G[Trusted M07 grouping and allocation]
  G --> H[One ready client and exact scope]
  H --> L[Proposed independent local operation]
  V --> L
  C[Approved policy and operation identity] --> L
  L --> Q{Complete and validated?}
  Q -->|yes| U[Restricted full local state and status]
  Q -->|no| X[Suppress update and report coarse failure]
  U --> Z[Close and release references]
  X --> Z
```

## Existing interface inventory

| Source and call | Input checks and result | Boundary and proposed adaptation |
| --- | --- | --- |
| [VerifiedPartitions(root)](../../machine_learning/preprocessing/boundaries.py) | Replays M02, verifies sources, eligibility, assignments and counts. binding(study) issues a session-bound binding | Source replay can scan all splits. Require separate approval and expose training only |
| [allocate(groups, scenario, *, seed=SEED)](../../federated_learning/partitioning.py) | Unique whole Group summaries, approved scenario and seed 7101 yield verified Allocation | Greedy failure need not mean infeasibility. Abort without retry |
| verify(groups, scenario, membership, *, seed=SEED) | Valid pairs and exact coverage yield checked Allocation and summaries | Does not prove source authority. Require authenticated preparation |
| authenticate(groups, scenario, private, trusted_digest) | Exact deterministic replay against canonical bytes and digest returns Allocation | Private in-memory check only. No retained historical membership |
| [HospitalClient(site)](../../federated_learning/hospital_client.py) | Exact sim-a, sim-b or sim-c creates uninitialized client | Only trusted preparation may call _prepare. Require ready state and current operation |
| Scope(site, scenario, task, feature, revision, width, count, feature_sha256, population, eligibility, split) | Frozen local descriptor. Only the exact issued object grants access with its ready client | Construction alone grants nothing. Bind operation to instance and verify fields independently |
| dataset(scope, *, partition="training") | Checks identity, state and partition. Returns immutable byte-backed X and y views | Reject foreign scopes. Release retained arrays explicitly |
| metadata() | Returns site and state plus ready task, scenario, feature and revision | No count, data or round identity. Leave unchanged |
| close() | Drops internal references and sets closed, returns None, safe to repeat | Cannot revoke outstanding arrays. Always close in cleanup |
| [State.zero(spec, config=Config())](../../machine_learning/models/state.py) | Registry match and exact task config type yield finite zero State | Default is diabetes only. Supply explicit task config |
| State.check(expected) | Checks feature compatibility and registry identity, returns None | Also check authorized parent, config and operation |
| State.extract() | Returns independent coefficient and intercept copies | No optimizer history. Revalidate at local ingress |
| [logistic.train(spec, initial, x, y, *, sample_weight=None)](../../machine_learning/models/logistic.py) | Checked State, finite matrix, both integer classes and optional exact balanced weights yield new State | initial.config controls all epochs. No independent round policy or cancellation |
| [serialization.dumps(state)](../../machine_learning/models/serialization.py) | State to bounded canonical JSON bytes including config | No session binding. Bind envelope separately |
| serialization.loads(data, expected) | Strict bytes, exact metadata, config, shapes and canonical re-encoding yield State | Caller must check authority, expected digest and freshness |

## Compatibility gates

[Registry](../m03/feature-registry.json) identities are independent. Match ordered inputs and outputs, SHA-256 feature digest, operation version 1 and the following tuples.

| Feature | Revision | Width |
| --- | ---: | ---: |
| diabetes-expanded-v2 | 2 | 20 |
| heart-minimal-v1 | 1 | 6 |
| heart-expanded-v2 | 2 | 18 |
| readmission-minimal-v1 | 1 | 13 |
| readmission-expanded-v2 | 2 | 25 |

Require finite float32 X (n,width), aligned uint8 y (n,), both classes [0,1], finite float64 coefficients (1,width) and intercept (1,). Binary logistic revision 1, SHA-256, maximum 16,384 serialized bytes. No aggregation across diseases, incompatible features or scenarios.

## Proposed internal operation

Accept one authorized HospitalClient and its live Scope, a compatible common global State, approved local policy and one operation identity. A trusted issuer checks authorization and parent before requesting local arrays. Compare scope count with positive integer n = len(X) = len(y) and the verified site summary. Reject Boolean, stale, duplicate, mismatched, zero or out-of-cohort counts. Keep counts internal pending privacy and G03 approval.

Return either a complete checked local State with private count, completed epochs, actual example visits, elapsed time and integrity metadata, or a failure status without parameters. Restrict private diagnostics to stage, resource usage and sanitized reason. Exclude rows, labels, tokens, paths, memberships and private digests. Coordinator status remains metadata-only. Any authorized update transfer needs separate review.

Link session, task, feature revision and digest, scenario, round, parent version and trusted fingerprint, site, policy digest and unique operation ID. Bind the resulting update ID to that tuple and its payload hash. Reject mismatches, duplicate sites and replay. Coordinate N08, M09, M10 and [G03](../../contracts/contract-registry.md) before wire decisions. No endpoint or ledger schema is established.

## Authorized lifetime

[Task 03](../../federated_learning/training_population_allocation.py) verifies context and audits allocations. [Task 04](../../federated_learning/scoped_dataset.py) verify_training(*, approved=False) is a verification entry point only. Future trusted preparation may reuse _buffers, _membership and _visit under separate review. Authenticate once per bounded approved operation, exhaust supervised training or successfully exit grouped_training before use, preserve all original predictor patterns or patient groups and share aligned views across compatible variants. Never join ephemeral tokens across streams. Reconstruct both scenarios only when authorized. Use one client per operation through all approved epochs. Expire on completion, deadline, revocation or failure, whichever comes first. Close in finally and release arrays and state references. No persisted clinical buffers or secure erasure claim.

See [optimizer policy](global-state-and-optimizer-policy.md), [risk register](local-training-security-and-decisions.md) and [experiment limits](scientific-experiment-protocol.md).
