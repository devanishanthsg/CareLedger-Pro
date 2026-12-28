# T2 · Durable audit order in the isolated MySQL schema

**Technical verification only.** [D12](../../docs/n05-c-d12-authentication-audit.md),
[the wire contract](../../docs/n05-c-authentication-contract-proposal.md) and
[frontend handoff](../../docs/n05-c-frontend-handoff.md) remain proposals.
The six historical D12 grant definitions describe the pre-ordinal test.
No authority to provision operational users, deploy, issue tokens or expose routes.

## T4 release restrictions

The original T2 evidence and its isolated path below remain historical. The
[release guard](../../backend/app/db/audit_release.py) adds two rehearsal paths.
It does not enable either existing project database. Ordinary online Alembic
commands without an injected connection, including stamp, fail before connecting.
Do not run historical N03 commands on this branch.

| Database | Allowed migration identity | Boundary |
|---|---|---|
| careledger_restore_t3_dev | clp_restore_dev | Fresh verified development restore. Independent disposable experiment only. |
| careledger_pro_audit_t4 | clp_t4_migrate | New empty synthetic experiment. Initialize 0001_n02 on an empty schema first. |
| careledger_pro_test and its restore | none | Preserve legacy evidence and pending outbox entries. Never dispatch them. |
| careledger_pro | none authorized | Requires a separate reviewed release with an owner-approved manifest digest. No live digest is pinned. |

Use a verified TLS loopback connection with the exact role-free account and
server UUID. Confirm exclusive maintenance and no other writers independently.
Acquire the zero-wait named lock using the release module's LOCK prefix plus
the exact schema name on that same physical connection. End the lock-acquisition
transaction. Named locks are cooperative and survive DDL. Release explicitly
in finally, verify release, then disconnect and check absence independently.

For a scoped upgrade supply Alembic Config attributes connection, release
(a Manifest), approval (the independently authorized manifest digest) and
backup (the verified encrypted artifact Path, or None only for the empty
experiment). Use the exact revision 0002_audit_ordinal. Compare inventory
against the independently verified baseline. The schema fingerprint removes
only volatile table AUTO_INCREMENT counters. Retain the original raw DDL
hashes and compare counters separately during restore verification. Require
the 0001_n02 stamp, original 234 domain columns, exact table set, InnoDB,
strict UTC READ COMMITTED, integrity checks, empty audit history, no checkpoint
intents or ledger transactions, seed zero, separate UUIDv4 stream reference
and an authorization window of at most one hour. Never reuse the experiment
identifier. This UUID labels the external manifest and is not a new C22 field.
Keep each experiment offline and isolated from any shared checkpoint stream.

The operator must verify the restore and sign off on provenance outside the
application. A digest alone proves neither operator identity nor external
history. Development additionally requires an explicit owner declaration of
no external predecessor or reserved positions and a reviewed immutable pin.
Do not pin when continuity is unresolved. Starting above historical ranges
requires a different design because the current allocator checks the local tail.
There is no operational override switch. Fail closed on mixed DDL and
rehearse recovery by rebuilding only freshly owned disposable environments.

Integration tests now require CLP_T4_TEST_ENV and CLP_T4_READER_ENV scoped
to the clean schema with clp_t4_test and clp_t4_reader respectively. They
never fall back to historical environment files. Both run in test mode.
Use isolated secrets and remove temporary access after testing. Do not keep
a permanent replacement. The offline nullable C22 check runs from
backend/audit_tests with `go test c22_test.go` using the standard library.
It defines a separate test profile and leaves the N09-A decoder unchanged.

## Inventory and cutover

| Revision | Domain tables | Domain columns | Including alembic_version |
|---|---:|---:|---:|
| 0001_n02, frozen | 23 | 234 | 24 tables |
| 0002_audit_ordinal | 24 | 238 | 25 tables |

The [reference SQL](../schema.sql) describes structure only. The [revision](../../backend/alembic/versions/0002_audit_ordinal.py)
owns initialization. One new InnoDB table has a primary key restricted to
stream 1 and a last_ordinal counter. The only other changes are two columns,
one unique index and one check on audit_events. Its original 15 fields and
all relationships remain. Neither a generated id nor ordinal_no within a
batch establishes cross-transaction commit order.

1. Require exclusive maintenance. Quiesce every writer, checkpoint process and
   provisioner. Verify revision, schema, known accounts, trusted backup, restore
   plan, resources and complete checkpoint history including external commitments.
   Compare fingerprints of original columns, checkpoint rows and membership.
2. The T2 revision accepts only the named disposable database and migration
   identity. Require explicit synthetic_no_prior_ranges after verifying that
   the synthetic legacy batch has never established a global range. Preserve
   historical batch positions exactly. No derivation from timestamps, no
   redigesting and no new checkpoint genesis. Any unknown or committed range
   blocks operational use. A future approved migration must reconcile the
   authoritative chain and database, establish continuity above all reserved
   positions and define legacy coverage, gaps and range verification before
   choosing any seed. This revision supports **only** the proven empty stream.
3. Add is_legacy with initial default 1 and event_ordinal NULL. Alter only
   the default to 0 for later inserts. Legacy rows remain (1, NULL), including
   old schema_version 1. Their historical digest, timestamp and links stand.
   New rows require (0, 1..9007199254740991) with millisecond alignment.
   The unique index permits multiple historical NULLs. Never give an ordinary
   writer INSERT or UPDATE on is_legacy. An unrestricted maintenance role can
   still set it. Remove all broad write paths during any real cutover.
4. Create the allocator and insert (1, 0) exactly once. Check physical
   parity, revision, singleton, fingerprints and defaults before releasing
   maintenance. The T2 backend expects the new head. Its readiness fails
   closed on 0001_n02. Keep the matching older backend on both existing
   schemas. Health behavior and routes are unchanged.

MySQL DDL commits separately. A failed revision can leave columns, the old
default, a missing counter or a stale version stamp. On failure keep writers
offline. Inspect alembic_version, SHOW CREATE TABLE, enforced checks, indexes,
counter, evidence and fingerprints. Stop on mixed state. Upgrade rejects
pre-existing T2 objects at the old revision. A repeat at head is a no-op,
so verify parity independently. Never stamp through drift or rerun a seed.
For an owned disposable failure, close all connections and retire only that
environment. For a future real installation require a reviewed forward repair
or verified coordinated restoration preserving all later evidence and external
ranges. The disposable downgrade requires exclusive maintenance, exactly one
zero counter and no ordinal rows. DDL releases locks. It cannot protect
against another maintainer or make a sequence of statements atomic.

## Transaction contract

Use [append_auth_event](../../backend/app/db/audit.py) last in a caller-owned
SQLAlchemy Connection transaction. Require UTC, READ COMMITTED, InnoDB,
autocommit off and bounded waits. No savepoint, independent commit or implicit
retry. Prepare stable UUIDv4 event and request IDs first. Validate credentials,
capacity and policy outside the short unit. Observe the [global order](transactions.md)
through all applicable resource classes. Revalidate under locks, including
user FOR UPDATE, then site and membership FOR SHARE when applicable. Check
the exact old state and affected count. For bootstrap, hash first and take the
zero-wait cooperative lock on an unpooled connection before the transaction.
Always release explicitly and disconnect. Require other provisioners offline.

Resolve immutable public IDs before the last lock. Lock the sole allocator
row FOR UPDATE. Check exhaustion and compare its value to the indexed high
ordinal under the lock. This detects tail drift. An independent coverage pass
must detect interior holes. Compute last + 1, construct the closed 14-key
CJ1 projection, hash CLP/AUDIT/1 followed by one zero byte and that UTF-8
document, insert, then advance once with the prior value as a predicate.
Hold until outer commit or rollback. No new business locks, hashing of
passwords, remote calls or slow work in this section. Serialization is a
throughput tradeoff. Rollback restores the position and business state.
On any exception abandon the entire unit. Do not return success until commit.

Reconstruction uses only the persisted ordinal, event-time role, exact
metadata, UTC time and immutable public mappings. Never substitute the
current role. Reject malformed data and digest mismatch. Protect public ID
mappings for the evidence lifetime. Checkpoint association and the digest
itself stay outside the hash. Only the two proposed successful event types
are supported. No generic CJ1 decoder, login sampler or checkpoint worker.

For unknown outcomes suppress success and replay. After transaction termination
an independent reviewer must match a protected prior intent, stable event
UUID, request, subject, site, recomputed bytes and digest, expected versions,
credential time and updated_at. A later advancement alone cannot confirm
the intent. A mismatch, missing evidence or lost intent requires investigation.
The test retained expected evidence in memory. Durable intent custody, crash
recovery and reviewer authorization remain open.

Discover eligible, unlinked new events with an ascending anti-join, bounded
to 1–256, including earlier positions behind any cursor. Reconcile membership
independently against expected positions. Freeze and verify ordered batch
positions, counts and digest under the future T17 contract. Pause on unknown
gaps. Linked does not mean confirmed. No ledger submission or batch digest
protocol was implemented.

## Restricted grant delta for separate approval

Retain [G1–G6](../../docs/n05-c-d12-authentication-audit.md) with the following
additions for each of the logout and offline bootstrap identities, on the
approved schema and 127.0.0.1 only. No grants to runtime. No grant option.

| Object | Additional rights | Reason |
|---|---|---|
| audit_events | INSERT (event_ordinal), SELECT (event_ordinal) | Persist position and check the stream tail. No payload read. |
| audit_ordinal_allocator | SELECT (stream_id, last_ordinal), UPDATE (last_ordinal) | Lock singleton and conditionally advance. No insertion, key change or deletion. |

The independent test reviewer had only SELECT on users (id, public_id,
token_version, state_version, updated_at, credential_at), hospitals (id,
public_id), all 17 explicit audit_events columns and both allocator columns.
The latter supports allocator checks during verification. No password read
or write access. Limit reviewer custody and scope before deployment. Column
grants alone cannot enforce correct progression or truthful evidence.
A compromised writer could invent events or corrupt the counter.

## Reproduction and acceptance

Use a separately authorized empty careledger_pro_audit_t2, never either
existing project schema. After checking name availability and reserving
exclusive ownership, provide temporary TLS loopback engines in memory only.
Use clp_t2_migrate with schema SELECT, INSERT, UPDATE, CREATE, DROP, ALTER,
REFERENCES and INDEX. Call [verify.migrate](../../backend/audit_tests/verify.py)
before creating column grants. Supply verify.run with engines keyed by
migrate, test, reader, logout, bootstrap and review, each matched to
clp_t2_ plus that key at 127.0.0.1. Use unpooled connections for the scenario.
The synthetic test role has schema SELECT, INSERT and UPDATE. Reader has
schema SELECT. Limit logout to two connections for contention. Verify
session policy, no inherited privileges and no concurrent provisioning.
Run with Python assertions enabled. No administrator test queries.

Run backend tests separately. For mysql_tests inject disposable test and
reader engines with the same two-slot pool policy through a private test
adapter. Keep the normal runtime endpoint allowlist intact. Never use real
project settings as fallback. On every exit dispose all pools, lock the
temporary identities, check zero sessions, remove only owned identities,
recheck ownership and drop only the newly created disposable schema.
Verify account, grant, lock and schema absence and compare original snapshots.

Local MySQL 8.0.44 passed the following synthetic checks. The 30 existing
MySQL regressions used the same upgraded schema for both access profiles.
The 250 original offline tests and 14 new offline cases passed. The ordered
scenario below is separate from pytest counts.

| Case | Observed result |
|---|---|
| O01 | First successful bootstrap obtained 1 after an aborted insert. |
| O02 | Restricted logout committed 2. |
| O03 | Duplicate position returned 1062. |
| O04 | NULL and zero rejected. Both writers denied legacy override. |
| O05 | Above-limit values rejected. Exhaustion and tail drift aborted. |
| O06 | Distinct subjects on two simultaneous connections committed 3 then 4. |
| O07 | Competing NOWAIT returned 3572 under the held stream lock. |
| O08 | Invalid UUID before insert rolled back state. |
| O09 | Explicit rollback after insertion left no event. |
| O10 | Duplicate event insert aborted both user and counter changes. |
| O11 | Independent reader saw the complete before and after states. |
| O12 | Counter and count returned to 2. Position 3 was reused safely. |
| O13 | Reused event UUID returned 1062. Original evidence remained. |
| O14 | V01–V03 read back 528, 427 and 486 bytes with exact fixture digests at 41–43 inside a rollback-only transaction. Committed events also reconstructed independently. Modified metadata failed verification. |
| O15 | Legacy event, checkpoint and link fingerprints matched across migration. |
| O16 | Linking position 3 preserved its digest. |
| O17 | A one-row discovery returned 1 despite linkage at 3. |
| O18 | Independent membership query confirmed uncovered 1, 2 and 4. |
| O19 | No temporary sessions, locks, identities, grants or schema remained. |
| O20 | Physical parity, repeat upgrade, empty-stream downgrade, re-upgrade and refusal after evidence passed. |

The synthetic administrator used a random input, the existing NFC and
15–128 character policy, Argon2id at 64 MiB, three passes, one lane and one
active job. The test-only deny fixture proves no breach coverage. No verified
offline compromised-password source was identified in project resources.
Seek approval for a small versioned, integrity-checked offline list of frequent
breached values with documented provenance, coverage and refresh cadence,
plus common and contextual denial. Block operational provisioning when the
source is missing or stale. No external password lookup.

Reported data/index bytes were 409600/901120 across 25 tables, 16384/98304
for audit_events and 16384/0 for the allocator at each sample. Allocated
pages can include slack and statistics can lag. No precise per-row, file,
log or hard-quota claim. Preserve research evidence. At 24 MB warn, at
28 MB stop sampled writes and new login issuance, reserve 4 MB for mandatory
events, and stop unrecordable work at the proposed 32 MB ceiling. Require
a conservative serialized reservation and approval of sampling and retention.
No automatic purge. MySQL 8.4 LTS remains unverified. Joint review, operational
cutover, screening and public authentication remain blocked or deferred.
