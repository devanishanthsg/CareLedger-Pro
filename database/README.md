# CareLedger-Pro database design · N02

**T2 branch update.** The [isolated ordinal revision](docs/audit-ordinal.md) adds one
table and four columns to the historical inventory below. The reference DDL and
dictionary reflect that revision. N02 and N03 remain the historical baseline.
Do not use this branch to upgrade or serve the existing project databases.

**N02 reference schema.** [N03 execution evidence and instructions](docs/n03-integration.md) cover local synthetic use on MySQL 8.0.44. This is a research coordinator for three simulated hospitals. Diabetes comes first. Heart disease and 30-day readmission reuse the same relations. Clinical validation remains outside this prototype.

Start with the [four ER diagrams](docs/erd.md), then consult the [reference SQL](schema.sql), [column dictionary](docs/data-dictionary.md), [invariants and transaction boundaries](docs/transactions.md), [index inventory](docs/indexes.md), [capacity model](docs/storage-budget.md) and [synthetic acceptance plan](tests/acceptance-cases.md).

## Compatibility and evidence boundary

Target a patched [MySQL 8.4 LTS](https://dev.mysql.com/doc/refman/8.4/en/mysql-releases.html) with InnoDB, strict mode and UTC sessions. Retest on the selected 8.4 build before deployment. Require enforced [CHECK constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html), exact primary or unique [foreign key targets](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html), utf8mb4_0900_bin and queue-only [locking reads with SKIP LOCKED](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html). Use restrictive FK defaults without cascades. No JSON, generated columns or deferred enforcement needed. The single ALTER closes a table definition cycle. No row needs a missing parent.

The [baseline](../docs/project-baseline.md), [registry](../contracts/contract-registry.md), [corrections](../contracts/corrections-register.md), earlier G02/G03 task briefs and explicit N02 and N02-R1 requirements inform this proposal. The full resulting architecture and wire reports were unavailable. The registry indexes interfaces only. N02-R1 supplies the G03 working limits below. Shared approval remains pending. Additional state edges, timing, signer rejection rules, receipt fields and comparison mappings are proposals. Do not freeze a wire contract from these column choices.

## Inventory and sources of truth

Fifteen baseline tables plus eight supporting relations. The coordinator owns SQL persistence. Hospitals retain raw records, splits, local inference inputs and predictions. Immutable restricted files hold numerical artifacts. The ledger application owns committed state. MySQL records operational state and reconciliation evidence.

| Baseline group | Tables and relationship |
|---|---|
| Identity | users and hospitals connect through hospital_memberships. One permanent organization per hospital principal. |
| Training | training_sessions fixes the profile. session_hospitals freezes enrollment. training_rounds identifies attempts. round_participants constrains the roster. |
| Artifacts | model_updates stores one accepted contribution per slot. global_models gives each version one place in the registry. |
| Learning evidence | merkle_proofs follows an accepted leaf. evaluation_metrics belongs to an aggregate run. |
| Operations | background_jobs claims general tasks. outbox_events owns ledger intent. blockchain_transactions attaches exact signing and confirmation evidence. audit_events preserves sanitized changes. |

| Supporting table | Why it is separate |
|---|---|
| training_profiles | Reuse one approved immutable pair of feature and training specifications across experiments. Independent feature editing is out of scope. The same feature version must resolve to the same digest across profiles, checked on approval under a serialized administrator workflow. |
| idempotency_records | Keep original command outcomes independent of mutable resource state. |
| round_manifests | Pin one freeze header and commitment per attempt. |
| round_manifest_entries | Preserve exact order and membership with relational input checks. |
| blockchain_signers | Serialize outstanding reservations across independent outbox rows. |
| audit_checkpoints | Bind one batch count and digest to its own dispatch. |
| audit_checkpoint_entries | Record precise event order despite gaps, concurrent commits and retries. |
| evaluation_runs | Share one provenance record across multiple metrics and prevent ambiguous comparisons. |

## Representation and authority

- Lowercase snake_case. PRIMARY denotes clustered identity. uq_, fk_, ck_ and ix_ identify unique, reference, check and lookup structures. BIGINT UNSIGNED surrogate keys keep public UUIDs out of most joins. Small association tables use natural composite keys. IDs are opaque and never imply time ordering.
- Public UUIDv4 values use BINARY(16) in network order, Python UUID.bytes and UUID(bytes=raw), never bytes_le or time-swapped layout. Validate canonical hyphenated text, version, variant and exact length before binding. Encode SHA-256 as BINARY(32), decode exactly 64 hex digits, emit lowercase. Reject short binary values before MySQL padding. Avoid CHAR(36) and hex index expansion.
- DATETIME(6) holds UTC without implicit conversion. Bind explicit times and update updated_at on each guarded write. Lease comparisons use the database UTC clock. Unsigned counts and versions must fit before arithmetic. Fail closed on overflow. Approximate metrics use finite DOUBLE. Integer-valued measures must round-trip exactly or be rejected.
- utf8mb4 text uses explicit case-sensitive binary comparison. Restrict codes to agreed ASCII syntax, trim and lowercase login names, uppercase organization codes and reject whitespace, ambiguous variants and empty identifiers. User-facing synthetic labels may use Unicode. Allowlist reason codes and units by version. No SQL default implies a business approval. Nullable fields represent absent or pending facts as specified in the dictionary.
- Store exact canonical application payload and signed envelope separately. No JSON reserialization, regeneration from current state or unbounded message storage. Preserve versioned original bytes in immutable storage for referenced specifications, manifests and externally retained evidence. Each reference is an opaque approved key, never an arbitrary path. Bind digest, version and byte size where applicable.
## G03 working limits · N02-R1

| Boundary | Proposed enforcement |
|---|---|
| Session (G03 C06) | Require exactly three distinct active hospitals and an integer target from 1 through 100. T04 rejects invalid input before any durable session, job or ledger intent. Both count and target are NOT NULL. ck_session_bounds checks the count and inclusive range. |
| CLM1 | Binary logistic model, big-endian float64 coefficients (1, d) and intercept, labels 0 and 1, raw 32-byte feature hash. Match approved d up to 1,024 and exactly 50 + 8d bytes, at most 8,242. Monish's approval is pending. |
| Multipart | At most 8,192 metadata bytes, 16,384 artifact bytes and 32,768 total bytes including overhead. Check every bound. SQL caps both file size fields. N04 must count actual bytes. |
| Training weight | Positive integer bounded by the approved profile. Count unique eligible local examples once regardless of epochs. The 10,000,000 SQL ceiling grants no scientific approval. The actual dataset and dimension remain open. |
| Manifest | Three accepted updates, distinct hospital, update and submission UUIDs, sorted by canonical hospital UUID ASCII bytes. |
| Ledger v1 | Proposed CJ1, Ed25519 candidate with 64 decoded signature bytes. Complete signed bytes including signature must fit 4,096. Payload capacity is also 4,096. Separate confirmation evidence capacity is 4,096 and audit metadata capacity is 1,024. |
| Signer | Chain and signer IDs use 1–64 ASCII characters. Positive sequence through 9007199254740991, one unresolved reservation at most. Never assume rejection consumes a sequence. |

See [validation and recovery](docs/transactions.md) for guards beyond SQL. No medical feature names, dataset dimensions or preprocessing rules have been selected.

## Security and retention

Use local-only exposure, protected transport if crossing a trust boundary, separate restricted migration credentials and a least-privilege service account. No runtime DDL or history deletion. Grant insert/read on immutable evidence and column-scoped changes only where practical. Guard mutable registry, signer and queue fields in narrowly reviewed repositories. Restrict operator repair, require documented authorization and audit each intervention. Protect encrypted backups, keys and restore access independently. Test restore and evidence reconciliation.

Keep secrets outside version control in restricted configuration. Redact DSNs, binds, headers, authentication details and exception text. Parameterize values and allowlist dynamic identifiers. No plaintext credentials, bearer tokens, private keys, patient data, raw requests, arbitrary rejected inputs or full model bytes. Only encoded Argon2id verifiers in the credential field. No default administrator. Audit approved minimal structured facts and controlled codes.

Hospital isolation requires explicit backend authorization on every read, mutation, artifact request and historical replay. Verify token version, live identity, role, active hospital, membership, enrollment, resource ownership and service operation scope. No implicit row isolation. Administrators act under separate permissions without a membership. Never reassign a hospital principal. Revoke softly, rotate credentials, bump token version and preserve membership transition history in audit. Retain linked experimental, security and deduplication evidence through the approved research and recovery horizon. No automatic purge. Resolve legal holds, backup expiry and jointly approved retention before any removal.

## Static review boundary

The N02 structural check read the SQL as text with Python's standard library. It compared 23 primary keys, 28 alternate unique keys, 26 other indexes, 234 column definitions, 32 references and 53 checks with the supporting documents. It checked FK types and parent tuples, creation order, the supplied lifecycle sets, diagram edges, local links, file scope and common secret patterns. The acceptance plan contains 69 future cases, including nine G05-F01 session boundary cases. This check does not parse the full MySQL grammar, render Mermaid, execute a migration or verify engine behavior.

## Review and implementation gates

**Monish** reviews interfaces. Nishanth owns database implementation.

- [ ] Check principal-to-hospital mapping, roles and frontend receipt fields.
- [ ] Confirm feature references, profile versioning, format, sample semantics and artifact limits.
- [ ] Reconcile session, round and model lifecycles, including version zero, blocking and post-freeze behavior.
- [ ] Approve evaluation comparisons, split and dataset provenance, metric identifiers, units, undefined values and privacy thresholds.

Keep [shared reviews and feasibility work](../docs/outstanding-verifications.md) open, including G01 confirmation, G02 review, joint G03 approval, G04 shared review, dataset licensing, ML/FedAvg, CLM1, driver compatibility, Go/CometBFT, validator resources, security, signing, recovery, research and storage evidence. Preserve N01-F01 body enforcement, F02 dependency vulnerability review, F03 frontend origin, F04 scientific stack compatibility, F05 offline Swagger assets, F06 shared README status and F07 independent review. N01 and N02 are integrated on develop under [G05-R3](../docs/development-workflow.md#g05-r3-prerequisite-review).

C-FIX-01 distribution, 02 Python/Go CJ1 fixtures, 03 durable replay, 04 post-freeze deactivation, 05 trusted RPC limits and 06 hospital-local inference remain open. Only the physical design portion of C-FIX-03 is addressed here. The separately published N09-A prototype supplies limited evidence for C-FIX-02 and C-FIX-05. N03 verifies receipt persistence across connections. Service replay remains open.

**Original N02 handoff criteria**

See the [N03 results](docs/n03-integration.md) for completed steps and remaining work.

1. Approve a patched MySQL release and driver. Verify strict mode, collation, UTC, unsigned mappings, binary round trips, enforced checks and queue locking in a disposable schema.
2. Map SQLAlchemy types, relationships and constraint names, including the late base FK. Initialize Alembic and generate a reviewed initial migration as the only authoritative executable history. Compare information_schema, SHOW CREATE TABLE and indexes with this snapshot. Resolve drift by review. Never bootstrap both paths.
3. Configure an engine with bounded timeouts and a small pool per process (start testing with two connections and zero overflow). Budget the combined service and worker cap. Use one short-lived session per unit of work, explicit READ COMMITTED, rollback on error and close in finally. Implement scoped repositories, lock ordering, guarded updates and retry policy.
4. Test migration on an empty disposable instance, recovery from failed DDL, concurrency, authorization and all [future cases](tests/acceptance-cases.md). Integrate a bounded dependency health probe and verify readiness failure behavior. Measure installation, files, temporary space, logs and backup peaks on each volume before claiming feasibility.
