# N05-C-N-R2 · D12 architecture and C22 correction

**Approach A selected by Nishanth for local synthetic research.** The original
R1 review milestone is accepted. D12 operational execution is held. Test
identities and grants require separate confirmation of the exact private plan.
No public routes, account provisioning, schema change or deployment follows.
See [the contract](n05-c-authentication-contract-proposal.md) and
[future proof](n05-c-endpoint-acceptance.md#d12--future-privilege-tests).

## Decision and trust boundary

Nishanth accepts that the application and offline operator must enforce
row selection, positive progression, mandatory evidence and single initial
administrator creation. A compromised writer remains a risk. No production
certification or independent database enforcement of these rules is claimed.
B remains an alternative if that trust boundary changes.

| Question | A · separate column-limited writers | B · restricted procedures |
|---|---|---|
| Security and credentials | Two distinct loopback identities. One long-lived secret confined to logout, one short-lived offline bootstrap secret. A stolen writer can act beyond its intended command. | Separate callers with EXECUTE on only the corresponding procedure. Dedicated least-privilege, noninteractive definers hold underlying DML. Never use an admin definer. Caller secrets and forged arguments remain risks. |
| Scope and audit | Column grants restrict fields across all rows. A direct writer can reset counters, insert invented events, skip the audit or create multiple users. | A fixed procedure can own locking, increments, validation and paired insertion. To resist fabricated events it must derive fields from locked rows and verify encoding. An untrusted supplied digest is insufficient. |
| Atomicity | One SQLAlchemy unit owns rollback and commit. Application checks affected rows and audit success. | Use a dedicated clean session with one documented transaction owner and exception rollback. Avoid nested transactions and implicit commits. A procedure alone does not ensure atomicity. |
| Complexity and migration | Reuse mappings, bound projections and service checks. New isolated connection policies and administrative grants, no procedure migration. The C22 ordering gap below affects both approaches. | Version routine creation, security context, dependencies, deployment and reversal. Review creator privileges and implicit grants. Current migration role has no documented routine-management rights. |
| Testability | Stub the guard and errors, then exercise real restricted accounts and rollback. Explicitly demonstrate the direct-write trust gap. | Also test caller denial of raw DML, bad inputs, uncontrolled internal commits, definer changes, restore and routine drift. |
| Resources | One writer session at a time, indexed reads and one indexed audit insert. No hashing under locks. | Potentially fewer client round trips. Server validation and canonicalization consume database resources. No measurements or automatic efficiency claim. |
| MySQL 8.0.44 | Candidate InnoDB features exist. Exact column-grant locking, client authentication and negative rights untested. | Verify definer rights, SQL mode, handler rollback and grants on that engine. No routine exists here. |
| MySQL 8.4 LTS | Repeat exact allow and deny matrix, connection authentication, UTC precision, isolation and locking on an approved target. | Also reassess definer delegation, orphan objects and restore privileges on 8.4. Neither path is verified there. |

Reference rules for [8.0 locking](https://dev.mysql.com/doc/refman/8.0/en/innodb-locking-reads.html),
[8.4 locking](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html)
and [stored object security](https://dev.mysql.com/doc/refman/8.0/en/stored-objects-security.html).
A failed restricted locking test blocks A. Do not add table-wide UPDATE,
DELETE or LOCK TABLES as a workaround.

## Six proposed grants for testing existing columns

The [DDL](../database/schema.sql#L7-L59), [audit DDL](../database/schema.sql#L292-L319),
[ORM](../backend/app/db/operations.py#L30-L58) and [identity projection](../backend/app/auth/identity.py#L53-L115)
support these column names. The owner authorization sheet carries exact
account-management templates. These projections test the current schema only.
They do not provide durable C22 allocation or ordinal persistence. No general
object reads or implicit ORM loads.

| Reference | Proposed access | Required behavior and residual risk |
|---|---|---|
| G1 | users SELECT id, public_id, username_norm, account_role, credential_at, token_version, is_active, state_version and UPDATE token_version, state_version, updated_at | Revalidate login invariant and subject, lock and increment. No password read or write. Guard tenant, version and row in application. |
| G2 | hospitals SELECT id, public_id, is_active, state_version | Verify site with a shared lock. No site changes. |
| G3 | hospital_memberships SELECT user_id, hospital_id, membership_state, state_version | Discover then recheck binding under lock. No enrollment writes. |
| G4 | audit_events INSERT all 14 fields except generated id | Logout includes verified actor_id and applicable hospital_id. No history access. |
| G5 | users SELECT id, public_id, account_role, username_norm and INSERT all ten non-generated fields | Check admin and duplicate name, then insert exactly one. INSERT alone cannot enforce first-admin rules. |
| G6 | audit_events INSERT the G4 set minus actor_id and hospital_id | Omit both columns to use NULL defaults. Binding explicit NULL still names a column. No automatic ORM defaults that expand the projection. |

The [settings](../backend/app/core/config.py#L28-L46) and [engine](../backend/app/db/engine.py#L30-L53)
currently reject both additional names. Future work needs separate purpose-bound
constructors with exact identity, host, port, schema, session and credential
checks. Keep ordinary API configuration read-only. Reuse identity predicates,
including normalized name, role, current activation and affiliation. The
reader creates separate sessions and cannot supply the guarded transaction.
No need to grant verifier reads or audit-history reads to the writers.

## State changes and recovery

Follow [N02 lock order](../database/docs/transactions.md#L29-L40) and the
[wire outcomes](n05-c-authentication-contract-proposal.md#o--sign-out-the-account-everywhere).
Allocate a stable event UUID and request UUID before the unit. Use one
physical connection, READ COMMITTED, explicit transaction, bounded waits
and parameterized statements. MySQL supplies InnoDB atomicity, locks, unique
public IDs and login, type, foreign-key and check constraints. Application
code must enforce scope, order, exact increments, pairing and response timing.

1. **Logout.** Verify signed credentials first. Lock users by unique public
   UUID FOR UPDATE. Discover membership as a hint. Lock the hospital and then
   membership FOR SHARE, confirming the link and active states. ADMIN must
   have neither. Serialize missing membership on the user parent. Restart
   on changed discovery. Recheck validated expiry, credential time, actor,
   site and exact token version under lock. Require both counters below
   18446744073709551615. Match user ID, activation, prior credential time and
   both expected versions in the update. Add one to both versions and set UTC
   updated_at. Require exactly one changed row and one matching event.
2. **Bootstrap.** Nishanth is the designated operator. Exclusive maintenance,
   hidden input twice, matching full NFC normalization, local screening and
   the existing Argon2id hash must precede any database write. No registration,
   default or external credential submission. No approved local common or
   compromised-password list was identified in the reviewed project sources.
   Context checks alone cannot establish breach screening. Stop operational
   provisioning until source, coverage, integrity and offline use are verified.
   One dedicated unpooled session must acquire the cooperative server-wide
   lock `careledger_pro.admin_bootstrap.v1` with zero wait and result 1.
   Start the unit. Check for any ADMIN including disabled and any normalized
   name collision using ordinary SELECT. No FOR UPDATE privilege assumed.
   The lock does not stop independent writers. Require all other provisioners
   quiescent. Insert one active ADMIN, UUIDv4, both counters 1, UTC timestamps,
   no membership and one SYSTEM event. Never reset an existing identity.
   Always release on that session in finally, verify release result 1 and
   physically disconnect. A commit cannot release a [named lock](https://dev.mysql.com/doc/refman/8.0/en/locking-functions.html).
   On failure to confirm release, close the session, independently prove
   lock absence and block new attempts until resolved. Retire temporary access.
3. **Failure.** Commit only the complete pair. Roll back known failures. Use
   N02 bounded retry only for confirmed rolled-back transient lock failures,
   at most three total attempts with jitter, fresh checks and unchanged intent.
   Stop on stale state, expiry, overflow, denial or audit failure. No client
   replay. Persist a restricted operator reconciliation reference before
   dispatch if required for crash recovery. Such a reference and its custody
   need approval. Keep only UUIDs and safe operation data, never credentials.
4. **Uncertain commit.** Suppress success. Return 503 if a response remains
   possible. Clear browser state. Resolve on the authoritative server after
   transaction termination through an independently authorized reviewer.
   Match unique event public_id, correlation, actor, resource, recomputed
   digest and intended state. Later version advances may require history
   review. Request ID alone is not unique. A missing event with changed state,
   inconsistent evidence or lost correlation is an incident. Freeze retries.
   Even if absence and unchanged state are established, require a new
   deliberate authorized action. Never compensate by lowering a version,
   erasing an admin or deleting audit history.

## C22 direction and evidence limits

The local G03-N planning brief §28 asks for a design. The detailed G03
§§6.4, 6.8 and 21 were not found in the supplied earlier material or local
project history. Use the owner's R2 excerpts as proposed requirements.
N09-A §12 and the [pinned prototype mapping](https://github.com/devanishanthsg/CareLedger-Pro/blob/ba2a992de87d47f9797ccf9ed2c54172757af700/blockchain/docs/protocol-mapping.md#cj1-and-signatures)
corroborate the labels and encoding direction. Its two ledger schemas exclude
null. The supplied N09-A rules permit explicitly nullable fields. The
C22 nullable profile below needs independent agreement and Python/Go vectors.
No shared ratification, N13 implementation or checkpoint confirmation.

| R1 candidate superseded for review | R2 proposal |
|---|---|
| Positional array with no event ordinal | Versioned CJ1 evidence object with a durable positive event_ordinal |
| Plain digest over the array | SHA-256 over UTF-8 label, one zero byte and canonical evidence bytes |
| Six-digit UTC event text | Exactly three fractional digits and Z. Keep microsecond credential cutoff precision unchanged. |
| AUTH_LOGOUT_ALL | AUTH_LOGOUT with controlled account scope. AUTH_ADMIN_BOOTSTRAP remains a proposed addition. |
| Only outcome counters at login | Limited individual success evidence and bounded post-failure policy below |

Do not reinterpret or overwrite any historical bytes or digests. Preserve
legacy records separately by provenance. An existing version number alone
does not prove C22 encoding. Approve version allocation, any migration and
legacy coverage rules separately before writing operational evidence.

## Candidate immutable evidence projection

Use exactly the first 14 logical keys below, including required nulls.
Exclude only event_digest and checkpoint_id from the 16-field logical record.
Validate the full schema before projecting. Reject unknown keys anywhere.
Generate UUIDv4 in the service. Text is canonical lowercase hyphenated,
SQL BINARY(16) uses network byte order. No client-supplied authority.

| Logical field | [Physical mapping](../database/schema.sql#L292-L343) and constraints |
|---|---|
| audit_event_id | audit_events.public_id, unique and stable across reconciliation |
| audit_schema_version | schema_version, candidate integer 1 for fixtures only pending registry check |
| event_ordinal | Missing dedicated column. Positive integer through 9007199254740991. Allocation below. |
| event_type | event_type, exact registry value |
| actor_type | actor_kind, live ADMIN, HOSPITAL_USER, HOSPITAL_SERVICE or SYSTEM |
| actor_id | Resolve actor_id FK to users.public_id. JSON null only for SYSTEM. |
| hospital_id | Resolve hospital_id FK to hospitals.public_id for an authorized hospital role. Null for ADMIN or SYSTEM. |
| resource_type | resource_kind, USER for the successful state changes |
| resource_id | resource_uuid, affected public user ID. Resource pair null only on approved unauthenticated failures. |
| outcome | outcome_code, SUCCESS for committed changes |
| occurred_at | UTC DATETIME(6). Producer converts an aware instant to UTC and truncates to milliseconds before storage and formatting as YYYY-MM-DDTHH:mm:ss.sssZ. Require zero last three stored digits for new records. Reject imprecise or offset wire text. |
| request_id | request_id, server UUIDv4 or internal operator correlation UUID. No uniqueness assumption. |
| reason_code | reason_code, required controlled string in this profile |
| metadata | metadata_bytes, exact CJ1 object bytes, maximum 1,024 bytes. Embed the object, never a JSON string. |
| event_digest | event_digest, raw BINARY(32), lowercase 64 hex digits for interchange |
| checkpoint_id | Null until linked. Resolve audit_checkpoint_entries.audit_id through checkpoint_id to audit_checkpoints.public_id. A link does not prove ledger confirmation. |

Preserve immutable public ID mappings and controlled event-time role in
retained evidence. Never substitute a later role. Never expose internal
sequence IDs, secrets, plaintext, usernames attempted, patient data or
diagnostic text. Reject historical reconstruction if a mapping is missing.

### Bytes and examples

CJ1 uses strict UTF-8, no BOM, redundant whitespace, trailing newline or
extra bytes. Sort keys recursively by ascending ASCII bytes. Names match
`[a-z][a-z0-9_]*`. Printable ASCII values only, standard quote and backslash
escapes, literal solidus and HTML characters. Reject duplicates before
binding, unknown fields, coercions, negative zero, leading zeros, fractions
and exponents. Preserve array order in CJ1 generally. These two events permit
no arrays. Bound this proposed profile to 4,096 bytes and two object levels.
Compare received bytes with strict canonical re-encoding. Normalize producer
inputs only. Reject noncanonical incoming bytes.

- AUTH_LOGOUT · verified actor targets self, SUCCESS, USER_REQUEST,
  metadata `{"initiator":"SELF","scope":"ACCOUNT"}`. Covers all devices.
- AUTH_ADMIN_BOOTSTRAP · SYSTEM, actor_id and hospital_id null, new USER,
  SUCCESS, INITIAL_SETUP, metadata `{}`. Registry addition awaits review.
- Compute `SHA256(UTF8("CLP/AUDIT/1") || 0x00 || CJ1(evidence))` with a
  maintained library. Reserve `CLP/AUDIT-BATCH/1` for a separate approved
  ordered batch document using the same framing. No batch format inferred.

[Exact synthetic bytes and digests](n05-c-c22-vectors.json) include the
complete preimage in hex. V04–V06 reproduce V01 after producer time conversion,
metadata sorting and checkpoint projection. Each X case mutates the original
V01 CJ1 bytes once at the zero-based offset, removes delete_bytes bytes
and inserts the bytes decoded from insert_hex. Reject before digest delivery.

| Fixture | CJ1 bytes | SHA-256 including the domain prefix |
|---|---:|---|
| V01 · hospital logout | 528 | `87667729b5b6b544318c0df7994f5ede85d3e1a03d7491a80f3ae39295c94386` |
| V02 · SYSTEM bootstrap | 427 | `6a4f19ca5f1c367914fd992cd4f95603b536675709ad0472b2859162cb687057` |
| V03 · admin logout, null hospital | 486 | `50cf94010127dd39833e733b1a1dc33bfc8a7cb258de7524d8b4da2dbc7eb4f1` |

## Ordering and checkpoint safety · operational blocker

[Current DDL](../database/schema.sql#L292-L343) has an AUTO_INCREMENT
internal id and a batch-local ordinal_no. Neither supplies the durable
event_ordinal required **before** hashing and inserting. The six grants
cannot fill this gap. If transaction A reserves 41, B commits 42 first
and a worker advances its cursor to 42, A can later commit unseen.
A rollback can leave a permanent gap. Never rely on MAX(id), wall clock,
LAST_INSERT_ID after the evidence write or a watermark-only scan.
See [InnoDB allocation](https://dev.mysql.com/doc/refman/8.0/en/innodb-auto-increment-handling.html).

**Proposed migration, not authorized.** Add a unique durable event_ordinal
with a positive CJ1-safe range for new evidence and a dedicated transactional
sequence row. Define the legacy boundary without redigesting earlier rows.
After actor and resource locks, all producers must acquire the same allocator
row FOR UPDATE in a reviewed global order, advance by one, compute the bytes,
insert the ordinal and event, and hold the lock through commit. Rollback
undoes the allocation. Fail on exhaustion, missing row or allocator drift.
This serializes the short final section. It needs a new revision, mapping,
projection, allocator rights and concurrency tests. No such privileges
are included here. Synthetic vector ordinals are external fixture inputs
and cannot establish durable database reconstruction.

Future T17 must repeatedly select **all eligible uncovered rows** by indexed
anti-join, in bounded ascending event_ordinal batches of 1–256, including
lower ordinals behind any optimization cursor. Recheck membership under
locks and freeze a unique audit_id with contiguous batch ordinal_no from
zero. Reconcile legacy gaps explicitly. If global contiguous coverage is
required, pause at any unexplained gap until allocation or rollback is
resolved. Advancing the head cannot certify earlier coverage. Reconcile
ordered membership, count and batch digest independently. Track pending,
linked and confirmed evidence separately. No checkpoint submission here.

## Bounded evidence policy · proposed

No operational evidence writer is authorized. A required change and its
event must commit together. On known failure roll back first. A successful
rollback cannot also preserve an insert inside the failed unit. Uncertain
commit is its own state, never a definitive rejection.

| Outcome | Candidate evidence and behavior |
|---|---|
| Successful login | One AUTH_LOGIN_SUCCEEDED, SUCCESS, VERIFIED, verified actor and site, USER self, empty metadata. Separate bounded transaction before releasing the token. If mandatory evidence cannot commit, discard token and return generic 503. The event records verified issuance, never confirmed client receipt. |
| Wrong, unknown, disabled or changed identity | Generic 400 as D08. AUTH_LOGIN_FAILED, FAILURE, INVALID_CREDENTIALS, SYSTEM, null actor, site and resource pair. No per-name records. Use the bounded rule below. |
| Throttled login | 429 with Retry-After. Count RATE_LIMITED in memory only. No durable row per rejected request or lookup. |
| Rejected protected operation | Preserve the existing 400 or challenged 401. After rollback, candidate AUTH_OPERATION_REJECTED, FAILURE, REQUEST_REJECTED, SYSTEM with null identity and resource pair. Same bounded rule. Authenticated permission denial remains N06. |
| Database or capacity unavailable | Increment DB_UNAVAILABLE or CAPACITY_LIMIT locally, suppress recursion. Deny mandatory work safely with 503. No claim of durable capture during outage. |

For each of the two sampled failure classes, retain only the first eligible
individual event per UTC minute, with its actual correlation and empty
metadata. Propose at most one nonwaiting write attempt per class per minute,
one short transaction, no queue or retries. Use monotonic cooldown plus UTC
minute guard. On restart suppress that partial minute. Count suppressed,
lost, rate-limited and unavailable outcomes in fixed saturating uint32
counters for the current and previous minute, then discard those counters.
No source, identity, body, error detail or per-attempt history survives
that aggregation. Preserve generic replies. Test that the bounded recording
path does not reveal account existence. This is incomplete individual
coverage by design. Require separate approval for this loss policy,
additional event codes, one isolated evidence writer and allocation access.
Never expand logout rights for login or rejection evidence.

## Retention and capacity

Nishanth requires committed research evidence throughout development,
experimentation and evaluation. No automatic purge, overwrite, archival or
deletion. Require separate authorization for future disposal or archival.
Production retention remains deferred. Synthetic disposable fixtures are
separately controlled and never authorize removal of retained evidence.

Propose a configurable **32,000,000-byte** local ceiling, warning at 24,000,000
and reserving the last 4,000,000 for mandatory revocation and operator
evidence. This is about 1.07% of the preferred project allocation. Count
the whole shared audit table and indexes conservatively if attribution
is unavailable. Include the allocator and mapping overhead. Measure
data and index growth on isolated controlled samples, including page slack.
Reserve transaction and backup headroom independently. Metadata statistics
can lag. Require a safe measured reservation under serialization before
writes. Block if usage is uncertain, capacity is exhausted or the 1,000 MB
RAM or disk reserve would be breached. At 28 MB suspend sampled durable
writes and new mandatory login issuance. At the ceiling stop any operation
requiring unrecordable evidence. Local clearing never confirms global logout.
Keep the project under 3,000 MB unless separately approved. No automatic
extension to 4,000 MB. Reassess the quota after real allocation measurements.
