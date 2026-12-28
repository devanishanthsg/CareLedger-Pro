# N05-C-N-R1 · D12 decision proposal

**HELD · No account, SQL, migration or endpoint authorization.** This design
supports [D07 and D11](n05-c-authentication-contract-proposal.md). It records
no new rights. [N03](../database/docs/n03-integration.md#L41-L56) records
read-only runtime access. No current grants, live schema, connections or
routines were inspected. Leave the existing runtime, test and migration
roles untouched. Keep approval of contract semantics, provisioning, future
test execution and endpoint work separate.

## Recommendation and trust boundary

Recommend **A for local synthetic development** only if Nishanth accepts
that the application and offline operator enforce transaction invariants.
Require [future proof](n05-c-endpoint-acceptance.md#d12--future-privilege-tests)
on isolated fixtures before enabling either path. Choose B instead if the
database must reject a dishonest writer's direct DML. Neither choice lets
MySQL independently authenticate the bearer. There is no approval for either.

| Question | A · separate column-limited writers | B · restricted procedures |
|---|---|---|
| Security and credentials | Two distinct loopback identities. One long-lived secret confined to logout, one short-lived offline bootstrap secret. A stolen writer can act beyond its intended command. | Separate callers with EXECUTE on only the corresponding procedure. Dedicated least-privilege, noninteractive definers hold underlying DML. Never use an admin definer. Caller secrets and forged arguments remain risks. |
| Scope and audit | Column grants restrict fields across all rows. A direct writer can reset counters, insert invented events, skip the audit or create multiple users. | A fixed procedure can own locking, increments, validation and paired insertion. To resist fabricated events it must derive fields from locked rows and verify encoding. An untrusted supplied digest is insufficient. |
| Atomicity | One SQLAlchemy unit owns rollback and commit. Application checks affected rows and audit success. | Use a dedicated clean session with one documented transaction owner and exception rollback. Avoid nested transactions and implicit commits. A procedure alone does not ensure atomicity. |
| Complexity and migration | Reuse mappings, bound projections and service checks. New isolated connection policies and administrative grants, no table or procedure migration. | Version routine creation, security context, dependencies, deployment and reversal. Review creator privileges and implicit grants. Current migration role has no documented routine-management rights. |
| Testability | Stub the guard and errors, then exercise real restricted accounts and rollback. Explicitly demonstrate the direct-write trust gap. | Also test caller denial of raw DML, bad inputs, uncontrolled internal commits, definer changes, restore and routine drift. |
| Resources | One writer session at a time, indexed reads and one indexed audit insert. No hashing under locks. | Potentially fewer client round trips. Server validation and canonicalization consume database resources. No measurements or automatic efficiency claim. |
| MySQL 8.0.44 | Candidate InnoDB features exist. Exact column-grant locking, client authentication and negative rights untested. | Verify definer rights, SQL mode, handler rollback and grants on that engine. No routine exists here. |
| MySQL 8.4 LTS | Repeat exact allow and deny matrix, connection authentication, UTC precision, isolation and locking on an approved target. | Also reassess definer delegation, orphan objects and restore privileges on 8.4. Neither path is verified there. |

Reference rules for [8.0 locking](https://dev.mysql.com/doc/refman/8.0/en/innodb-locking-reads.html),
[8.4 locking](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html)
and [stored object security](https://dev.mysql.com/doc/refman/8.0/en/stored-objects-security.html).
A failed restricted locking test blocks A. Do not add table-wide UPDATE,
DELETE or LOCK TABLES as a workaround.

## Six proposed grants checked against source

The [DDL](../database/schema.sql#L7-L59), [audit DDL](../database/schema.sql#L292-L319),
[ORM](../backend/app/db/operations.py#L30-L58) and [identity projection](../backend/app/auth/identity.py#L53-L115)
support these column names. The owner authorization sheet carries exact
account-management templates. No general object reads or implicit ORM loads.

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
2. **Bootstrap.** During exclusive maintenance, screen locally and hash first.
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

## Minimum C22 candidate · unapproved

The supplied **G03-N §28** is a design brief. It requests authentication
success and failure categories, evidence after rollback, retention,
redaction and checkpoint distinctions. The [registry](../contracts/contract-registry.md#L30)
does not contain a ratified byte format, codebook or numeric retention term.
[N02](../database/docs/transactions.md#L118-L120) requires an allowlisted,
versioned event, digest excluding itself and preserved inputs. The following
narrow proposal requires owner and C22 review. No N13 implementation.

| event_type | outcome_code | reason_code | Actor, site and resource |
|---|---|---|---|
| AUTH_LOGOUT_ALL | SUCCESS | USER_REQUEST | Verified ADMIN, HOSPITAL_USER or HOSPITAL_SERVICE and internal user FK. Hospital FK for hospital roles only. USER and affected public user UUID. |
| AUTH_ADMIN_BOOTSTRAP | SUCCESS | INITIAL_SETUP | SYSTEM and NULL actor and site. USER and new administrator public UUID. |

One row per committed change. Use [N02 types](../backend/app/db/base.py#L17-L61).
Propose schema_version 1 only after checking registry collisions. Public
UUIDs are lowercase hyphenated UUIDv4 in text and network-order BINARY(16)
in SQL. Generate a fresh server request UUID or internal operator correlation
UUID and a separate unique event UUID. UTC occurred_at uses DATETIME(6).

**Candidate exact encoding.** Encode a single fixed-order JSON array as UTF-8
without BOM, whitespace or trailing newline. Only the defined ASCII labels,
digits, UUIDs, timestamps and JSON null are allowed. No escaping variants.
Version is the integer 1. Render UTC as `YYYY-MM-DDTHH:mm:ss.ffffffZ`.
Use immutable public IDs resolved from locked FK parents, never database
sequence numbers. Preserve those mappings for the full evidence lifetime.

```text
[schema_version,public_id,event_type,actor_kind,actor_public_uuid_or_null,hospital_public_uuid_or_null,resource_kind,resource_uuid,outcome_code,reason_code,occurred_at,request_id,metadata]
```

The notation lists positions. Quote strings as JSON. Metadata is the literal
empty object `{}`, stored as exactly two bytes 7B 7D in metadata_bytes and
embedded as an object. Reject other keys and representations. No attempted
username, password, hash, JWT, patient data, private key or raw errors. Link
operator approval through the correlation UUID in separate protected records.
Compute SHA-256 using a maintained library over exactly that array and store
32 raw bytes in event_digest. Exclude id, digest and later checkpoint links.
Require reviewed golden vectors and reconstruction from retained rows first.
A local digest is uncheckpointed evidence. Checkpoint membership belongs in
the existing batch links. Only independently confirmed ledger evidence can
support a commitment claim.

**Open audit policy.** Register proposed categories AUTH_LOGIN_SUCCESS,
AUTH_LOGIN_FAILURE and AUTH_CHANGE_REJECTED separately from these two
successful changes. No additional durable authentication event has a settled
write contract. C1 proposes bounded non-identifying counters for login and
current-user outcomes. Counters cannot satisfy individual failure retention.
N02 calls for separate controlled evidence after rollback. Do not insert
failure rows in a failed unit or misclassify uncertain commits. Require an
explicit decision on covered denials, unverified SYSTEM attribution, separate
post-rollback sink, limits, outage behavior and retention before release.
No extra login, rejection or current-user INSERT is included in G1–G6.

**Capacity and retention.** Preserve restricted immutable rows and mappings
through experiment and audit retention per the [dictionary](../database/docs/data-dictionary.md#L297-L317).
No automatic purge. Numeric duration, final disposal, independent recovery
access and hard storage allocation remain open. Budget one row per successful
change plus clustered data, unique public ID and four secondary indexes,
transaction logs and backup growth. Measure the data and index delta per
bounded synthetic batch before setting a quota. The two-byte metadata is
not a row-size estimate. Recheck the 3,000 MB preferred project allocation
and 1,000 MB disk and RAM reserves. Stop before a reserve breach or if
mandatory evidence cannot be stored. The 4,000 MB ceiling requires separate
conditions. No unbounded event-per-attempt sink.
