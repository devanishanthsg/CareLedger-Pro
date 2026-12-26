# Storage sensitivity · estimates only

One diabetes experiment, three sites, one administrator and three principals. Let R be completed rounds without extra attempts. Each has three accepted updates and one successor. Include version zero, one aggregate evaluation per round with eight scalars, twelve initial audit events and fifteen more per round. Assume one initial batch plus one checkpoint per round, each with an intent and transaction, and one commitment per global model. Assume two fixed jobs plus four per round. Vary batch policy and retry history before budgeting a real deployment.

## Inputs

Rows = fixed + slope × R. The two byte columns are arithmetic assumptions per logical row including its secondary entries separately. They are not measured page allocations.

| Table | Category | Fixed | Slope | Cluster estimate B | Secondary estimate B |
|---|---|---|---|---|---|
| users | Core | 4 | 0 | 234 | 74 |
| hospitals | Core | 3 | 0 | 120 | 73 |
| hospital_memberships | Core | 3 | 0 | 77 | 41 |
| training_profiles | Core | 1 | 0 | 285 | 56 |
| training_sessions | Core | 1 | 0 | 179 | 129 |
| session_hospitals | Core | 3 | 0 | 45 | 49 |
| training_rounds | Core | 0 | 1 | 151 | 208 |
| round_participants | Core | 0 | 3 | 93 | 64 |
| model_updates | Core | 0 | 3 | 238 | 152 |
| global_models | Core | 1 | 1 | 272 | 165 |
| round_manifests | Freeze | 0 | 1 | 161 | 0 |
| round_manifest_entries | Freeze | 0 | 3 | 69 | 50 |
| merkle_proofs | Proof | 0 | 3 | 106 | 0 |
| idempotency_records | Core | 2 | 3 | 194 | 0 |
| audit_events | Audit | 12 | 15 | 350 | 185 |
| audit_checkpoints | Audit | 1 | 1 | 88 | 32 |
| audit_checkpoint_entries | Audit | 12 | 15 | 38 | 26 |
| background_jobs | Work | 2 | 4 | 277 | 178 |
| blockchain_signers | Work | 1 | 0 | 122 | 0 |
| outbox_events | Work | 2 | 2 | 896 | 282 |
| blockchain_transactions | Work | 2 | 2 | 1460 | 166 |
| evaluation_runs | Evaluation | 0 | 1 | 288 | 137 |
| evaluation_metrics | Evaluation | 0 | 8 | 113 | 0 |

Use the [type storage guide](https://dev.mysql.com/doc/refman/8.4/en/storage-requirements.html) as a starting point. Count integer widths 1/2/4/8, DOUBLE and DATETIME(6) as 8, UUID as 16 and hash as 32 bytes. For simplicity budget nullable fields as populated even where mutually exclusive. Assume short ASCII strings of min(24, declared width) bytes except 96 for encoded verifier and 72 for artifact key. Assume metadata 96, proof 66, canonical payload 640, signed bytes 832 and confirmation 384. Add one length byte or two if maximum encoded length exceeds 255. Actual UTF-8 and payloads vary.

Allow 20 approximate clustered record overhead bytes plus a rounded nullable bitmap. For each secondary allow 8 overhead bytes plus declared key bytes and any missing primary columns once. Include the primary data in its category. Sum each column times row counts, then divide by 1024. These approximations omit page fill, separate overflow pages, B-tree internal nodes and allocation minima.

## Illustrative relational totals in KiB

The added round/submission unique index budgets 40 bytes per update (8 overhead + 8 round + 16 submission + 8 clustered ID). Both reduced ledger capacities still use two length bytes. The assumed 640-byte payload and 832-byte signed envelope are sizing examples only. The complete signed transaction must fit 4,096 bytes. Round each displayed figure independently.

| R | Core | Freeze | Proof | Evaluation | Audit | Work and ledger | Secondary | DB sum |
|---|---|---|---|---|---|---|---|---|
| 5 | 12.5 | 1.8 | 1.6 | 5.8 | 33.5 | 33.7 | 34.7 | 123.5 |
| 10 | 22.2 | 3.6 | 3.1 | 11.6 | 62.3 | 62.1 | 64.5 | 229.5 |
| 20 | 41.7 | 7.2 | 6.2 | 23.3 | 120.0 | 118.9 | 124.2 | 441.6 |
| 50 | 100.3 | 18.0 | 15.5 | 58.2 | 293.1 | 289.4 | 303.3 | 1077.9 |

## External CLM1 files in exact bytes

For a common dimension d, each artifact occupies 50 + 8d bytes. The sum is (4R + 1) × (50 + 8d). Each column uses a synthetic dimension, with 1,024 the proposed maximum. The study dimension remains undecided. The 16,384-byte ingestion limit is an outer bound. A valid maximum-dimension CLM1 file uses 8,242 bytes. No padding, staging copies or filesystem allocation rounding are included.

| R | Updates 3R | Models R + 1 | Files 4R + 1 | d = 8 | d = 64 | d = 256 | d = 1024 |
|---|---|---|---|---|---|---|---|
| 5 | 15 | 6 | 21 | 2394 | 11802 | 44058 | 173082 |
| 10 | 30 | 11 | 41 | 4674 | 23042 | 86018 | 337922 |
| 20 | 60 | 21 | 81 | 9234 | 45522 | 169938 | 667602 |
| 50 | 150 | 51 | 201 | 22914 | 112962 | 421698 | 1656642 |

For example, 50 rounds at d = 1,024 require 201 × 8,242 = 1,656,642 numerical bytes. Budget actual external specifications, manifest files, separate evidence, staging, quarantine and backups in addition to the relational rows above.

| Unmeasured component | Future evidence |
|---|---|
| MySQL installation | Per-volume change after installation |
| Tablespaces and runtime | Empty baseline, allocated table and index pages, startup and peak working files |
| Logs and temporary files | Redo, undo, binary and service log growth, temporary operations and peak migration workspace |

## Capacity gate

MySQL installation and runtime baseline are **unmeasured and excluded**, not zero. Total peak includes existing project, installation, empty-schema allocation, incremental table and index growth, redo/undo, binary and server logs, temporary tables, migrations, caches, off-chain files, backup and simultaneous staging. Do not add estimated row totals again to measured tablespaces. N03 should record per-volume deltas before installation, after startup and empty migration, after representative inserts and at peak rollback and recovery. N15 should repeat under load, measure physical allocation and add Go builds and frontend use. Logs and minimum allocations may dominate.

Target ₹0 and 3 GB per machine. Up to 4 GB only with at least 5 GB initially free. Preserve at least 1 GB on each affected volume throughout. The prior N01 allocation of 40,992,040 bytes was a separate snapshot. It establishes no MySQL capacity or throughput.
