# Project baseline

CareLedger-Pro is a research prototype for collaborative learning across three
simulated hospitals. The first experiment targets diabetes. Heart disease and
30-day readmission remain in scope. The planned implementation has no clinical
validation.

## Decisions carried forward

| Area | Proposed implementation and boundary |
|---|---|
| Interface | Monish's React client uses Nishanth's FastAPI REST API under `/api/v1`. Pydantic validates bounded requests. |
| Access | JWT access tokens, Argon2id password hashes and live account, hospital membership and resource checks. |
| Persistence | MySQL via SQLAlchemy and Alembic. A database-backed worker handles durable jobs. A transactional outbox records ledger work with model metadata. |
| Learning | Monish owns Scikit-learn, NumPy and Pandas processing, local training, sample-weighted FedAvg and evaluation. Nishanth owns orchestration and structural validation. |
| Evidence | SHA-256 identifies exact immutable model bytes. Merkle proofs bind accepted submissions to their round and count. Batch audit commitments cover retained off-chain evidence. |
| Consensus | CometBFT with a minimal deterministic Go ABCI application and separate persistent state per validator, subject to N09 feasibility. |

## Diabetes experiment

1. Enroll three distinct active hospitals under one approved feature and training profile.
2. Register and confirm model version zero before opening the first round.
3. Distribute the same verified model and compatible preprocessing specification.
   Each hospital trains locally. Sequential simulation is acceptable when documented.
4. Accept at most one compatible full parameter update per hospital. Require all
   three before freezing the manifest. Repeated epochs do not increase sample weights.
5. Aggregate the frozen set and register one immutable candidate. Commit the
   resulting model hash and the context-bound Merkle root together.
6. Confirm the matching committed application state and verify the bytes before
   distribution. Recover uncertain broadcasts through the original event identity.

CLM1 numerical artifacts, CJ1 canonical encoding and Ed25519 application
signatures are proposals. See the [contract registry](../contracts/contract-registry.md).

## Research limits

Patient records and inference inputs stay local. Individual numerical updates
can leak information. Inclusion proofs establish membership, while model quality
and correct aggregation require separate evidence. Coordinator signatures alone
cannot establish independent hospital authorship. Local validator processes
share a host failure domain. Trusted local RPC depends on that node's integrity.

## Resource limits

Use CPU-based local processes at ₹0. Avoid Docker, Kubernetes, mandatory GPUs,
paid services, heavy message brokers, unnecessary dependencies and dataset copies.
Prefer about 3 GB per computer. The 4 GB ceiling applies only with at least
5 GB initially available. Always preserve 1 GB free, including during builds.
Measure each installation volume separately. One computer's capacity says
nothing about the other computer's available space.

See [open verification requirements](outstanding-verifications.md).
