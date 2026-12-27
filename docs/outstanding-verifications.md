# Outstanding verifications

The remaining gates below stay open after the [G05-R3 prerequisite review](development-workflow.md#g05-r3-prerequisite-review).
The integrated backend suite and static design checks do not establish MySQL
runtime behavior, production security or research validity.

| Review point | Evidence or decision still required |
|---|---|
| G01–G04 | Monish's G01 confirmation and G02 peer review, joint G03 approval, review of the [six unresolved corrections](../contracts/corrections-register.md), and shared foundation review. |
| M01–M04 | Diabetes dataset selection, licensing, permitted use, target and class definitions, ordered features, common preprocessing and prevention of evaluation leakage. |
| M07–M10, N08 | Model family, initialization, optimizer state, learning rate, epochs, seed and missing-class semantics. Approve the FedAvg interface, sample weights and numerical tolerances. |
| M10, N12 | Approve CLM1 layout and dimensional limits. Verify compatible import, export, exact-byte hashing, safe storage and distribution. |
| N01–N07 | Verify Python framework and MySQL driver compatibility, SQLAlchemy and Alembic integration, locking, uniqueness, idempotency, multipart validation, account provisioning, JWT and Argon2id behavior. |
| N09-A, N10 | Build on the separate [single-validator evidence](https://github.com/devanishanthsg/CareLedger-Pro/pull/3). Validate integrated recovery, crash-safe persistence, replay scalability and key custody. |
| N09-B | Demonstrate four equal-power validators within resource limits. Compare application hashes and test quorum loss, recovery and independent state directories. |
| N10–N13 | Verify Python and Go CJ1 interoperability, Ed25519 compatibility, transaction identity, signer sequence recovery, trusted ledger confirmation and key protection. Decide whether independent hospital signatures are required. |
| N11–N13 | Generate and independently check cryptographic golden fixtures for canonical bytes, signing inputs, signatures, hashes, Merkle roots and proofs. Agree on checkpoint frequency and audit evidence retention. |
| N14, G05–G06 | Test hospital isolation, secret handling, invalid artifacts, tampering, duplicate submissions, expired leases, lost RPC responses, database failures, restarts and safe recovery. |
| N15, G08 | Measure actual dependency installation footprint, MySQL data, Go module and build caches, peak compilation storage, frontend dependencies, runtime growth and combined demonstration storage on each relevant volume. Preserve the 1 GB reserve. |
| M11–M12, G07 | Approve research evaluation methodology, controlled comparisons, split provenance, privacy thresholds, undefined metric handling, reproducibility and limitations. |

Record the evidence and reviewer before closing an item. Approval of a proposed
interface cannot establish that its implementation passed a test.
