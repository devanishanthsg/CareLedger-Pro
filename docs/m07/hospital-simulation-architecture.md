# M07 | Three simulated hospitals

Monish · Nishanth review pending · proposed local research architecture

## Trust and data flow

```mermaid
flowchart TD
  D[Immutable healthcare datasets] --> V[M02 authenticated replay]
  V --> T[Authenticated outer training only]
  V --> F[Protected fixed validation - separate evaluator]
  V --> R[Reserved testing - sealed]
  T --> P[Future deterministic private allocator]
  P --> A[Hospital A]
  P --> B[Hospital B]
  P --> C[Hospital C]
  A --> LA[Scoped training view A]
  B --> LB[Scoped training view B]
  C --> LC[Scoped training view C]
  LA --> TA[M08 local training A]
  LB --> TB[M08 local training B]
  LC --> TC[M08 local training C]
  TA -->|update and approved count| G[M09 weighted FedAvg]
  TB -->|update and approved count| G
  TC -->|update and approved count| G
```

A trusted local data steward runs replay and allocation. Only this boundary can see multiple sites' training membership. A, B and C are logical clients on one CPU host. Each consumes only its assigned scope and receives an independently checked copy of the authorized round state. M09 coordinates rounds and receives compatible updates and approved participation metadata only. No raw examples, labels, identifiers, membership, tokens or access handles enter orchestration. Neither separate objects nor a shared interpreter can isolate hostile code. No real hospital participation, network security or privacy guarantee follows.

## Existing evidence and compatibility gate

The [registry](../m03/feature-registry.json), [M06 handover](../m06/downstream-handover.md) and [inventory](../m06/integrated-verification-evidence.json) identify five retained contexts. The simulation allowlist excludes other registered schemas.

| Task | Feature | Revision | Width |
| --- | --- | ---: | ---: |
| diabetes | diabetes-expanded-v2 | 2 | 20 |
| heart | heart-minimal-v1 | 1 | 6 |
| heart | heart-expanded-v2 | 2 | 18 |
| readmission | readmission-minimal-v1 | 1 | 13 |
| readmission | readmission-expanded-v2 | 2 | 25 |

At each ingress and before aggregation require exact task, feature ID, revision, ordered feature SHA-256, operation version 1, float32 inputs, finite float64 coefficients (1, width) and intercept (1,), classes [0, 1], serialization revision 1 and at most 16,384 serialized bytes. Verify SHA-256 against trusted expectations. Reject mixed contexts even if dimensions coincide. Also bind scenario, common initialization, round, configuration and unique participating site. Never average across diseases, variants, runs or scenarios.

Existing [state](../../machine_learning/models/state.py) provides identity(spec), State.zero(spec, cfg), state.check(spec) and defensive state.extract(). [Serialization](../../machine_learning/models/serialization.py) provides dumps and loads(data, expected). [Logistic training](../../machine_learning/models/logistic.py) exposes train(spec, initial, x, y, *, sample_weight=None). These are local primitives. Round semantics, optimizer restart and weight policy require M08 review. Retained models are evidence only.

## Proposed internal interfaces

| Boundary | Inputs and permissions | Result |
| --- | --- | --- |
| Private scope issuer | Exact site enum sim-a / sim-b / sim-c for Hospital A / B / C, study, scenario, authenticated training binding and verified private assignment fingerprint | Short-lived site-bound reference, never a filesystem path or arbitrary partition selector |
| Local schema check | Reference plus expected model identity, ordered inputs, transformation and round authorization | Refuse mismatch before projection. Count eligible local observations after full verification |
| Local client | Scoped batches and approved global state copy | M08 local fit, validate output, strip private diagnostics before release |
| Coordinator-facing participation | Site, scenario, task, feature identity, round and state identity | Approved sample count for weighting, status and compatible update on success. Failure returns a coarse reason only |

Lifecycle proposed → bound → verified → ready → training → checked → released → closed. Failure at any step invalidates handles and pending output. Distinguish invalid scope, integrity failure, incompatible state, insufficient population and numerical failure. Reject stale/replayed transitions. Recovery starts with fresh authorization and replay.

These are provisional internal roles. [G03 registry](../../contracts/contract-registry.md) governs C04/C05 authority, C06/C07 lifecycle, C08 features, C10 updates and C12 algorithms. Resolve [C-FIX-01 and C-FIX-04](../../contracts/corrections-register.md) jointly before integration, including feature identity delivery and post-freeze site disablement. Suspend on revoked participation. No new wire fields, endpoints, credentials or frontend demo identity reuse.

See [allocation](scientific-partitioning-protocol.md), [isolation](hospital-data-isolation-and-security.md) and [delivery gates](implementation-roadmap.md).
