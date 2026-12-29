# M09 | Federated averaging architecture

Monish · proposed internal design for review by Nishanth. Task 01 defines responsibilities only. See the [numerical contract](aggregation-specification.md) and [verification plan](verification-plan.md).

## One round, one feature space

A future round consumes complete local states from [M08](../m08/m09-handover.md) and returns one candidate for review. Keep disease, feature profile and parent lineage independent across rounds. No client arrays, group keys, training interfaces or external data loaders belong in the numerical component.

| Stage | Responsibility | Boundary |
| --- | --- | --- |
| Freeze expectations | N08 supplies an independently authorized roster, common parent, preprocessing identity, approved training policy and per-site expected counts and executions | Synthetic tests substitute explicit trusted fixtures. Never derive expectations from submissions |
| Admit | Check successful completion, membership, unique execution and absence of replay | Backend authenticates submitters and persists outcomes. M09 checks consistency against the frozen view |
| Verify compatibility | Check the full Operation, profile, carrier, state and digest against independent expectations | N12 owns backend artifact integrity. Local checks still run on every input |
| Validate cohort | Reconcile counts, uniqueness and quorum. Freeze accepted inputs in site order | Reject the whole candidate on any invalid supplied item |
| Compute | Pure CPU component receives only compatible immutable parameters and checked counts | Bounded copies, no I/O, randomness, global mutation, training or registry writes |
| Verify and return | Check numerical invariants and canonical round trip. Return a candidate and restricted metadata | M10 alone owns authoritative publication, replacement and version advancement |

The proposed engine needs at most three states of width 25, plus fixed-size working vectors. Avoid retaining payloads in logs. A failure returns a coarse reason and no usable candidate. Orchestration, retries and dropout recovery remain outside the engine.

## Participation proposal

Expected means the frozen eligible roster drawn from sim-a, sim-b and sim-c. Received counts all submissions including repeats. Validated means individually accepted after all checks. Rejected covers supplied items that failed, with reasons. Missing means expected sites with no submission. An invalid submission cannot be reclassified as missing to rescue a round.

Configure a minimum between two and the expected roster size. Propose two distinct accepted hospitals for collaboration, subject to approval. Require all expected sites unless the round explicitly permits partial participation before it starts. For an approved partial round with A and C valid and B absent, use A and C only. Never insert zero models or reuse stale states. One site is allowed only in an isolated mathematical identity test. An empty roster, insufficient quorum or any rejection aborts. Report participation bias when sites are absent.

## G03 decisions to resolve jointly

The [registry](../../contracts/contract-registry.md) indexes proposed responsibilities. Executable schemas and approved vectors are unavailable. Local Python names are provisional for transport.

| Contract | Mapping and unresolved work |
| --- | --- |
| C07 | Bind Operation session, round and site to the authoritative lifecycle. Agree on deadlines, partial participation, freeze and post-freeze disablement |
| C09 | M08 revision 1 canonical JSON has no verified CLM1 mapping. Specify exact artifact bytes, type, limits, conversion, digest domain and compatibility fixtures |
| C10 | Authenticate hospital and execution, bind state digest, count evidence and terminal status to the round. Define rejection codes and disclosure rules |
| C11/C25 | Persist execution and idempotency keys, request fingerprints and original outcomes. Resolve restart, conflicting retries and duplicate races before admission |
| C13 | Agree on trusted manifest, count units, quorum, order, tolerances, candidate representation, failure semantics and reproducibility environment |
| C14 | Agree on registry parent lookup, stale candidate rejection and atomic version advancement under M10 |

Keep all [six corrections](../../contracts/corrections-register.md) open. C-FIX-01 concerns exact feature distribution. C-FIX-02 requires Python/Go CJ1 vectors separately from model JSON. C-FIX-03 and 04 govern durable retries and disablement. C-FIX-05 limits trusted RPC claims. C-FIX-06 leaves local inference integration separate. No contract is amended here.

## Threats and limits

A simulated site string cannot authenticate a hospital. A forged count changes influence even with well-formed parameters. Require independent count evidence and authenticated binding to the roster. Reject malformed payloads before arithmetic and repeated sites before weighting. A trusted hash can detect byte changes but cannot prove correct training, honest counts or benign updates.

A poisoned finite update can pass numerical checks. A compromised coordinator can omit sites or substitute expectations. Future independent review of frozen submissions and registry decisions is needed. Counts, contributor sets and updates can reveal private information, particularly in small rounds. Limit access and publish only approved coarse outcomes. FedAvg supplies no Byzantine fault tolerance, differential privacy, secure aggregation or general poisoning defense.

## Provisional roadmap

1. **Architecture** — reconcile M08 and document decisions, contracts and verification gates.
2. **Admission** — after review, define trusted synthetic contexts and reject incompatible or duplicate contributions without fitting.
3. **Numerical core** — after numerical policy approval, implement bounded full-state averaging and independent reference checks.
4. **Candidate verification** — integrate synthetic admission, quorum and canonical output checks across all five profiles. Keep registry writes disabled.
5. **Closure** — audit evidence, regressions, resource bounds and failure handling. Hand off to M10, N08 and N12. Genuine experiments require separate approval.
