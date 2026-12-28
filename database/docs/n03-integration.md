# N03-R1 · Local MySQL integration

**Historical instructions for revision 0001_n02 only.** On the T2 branch
head is an isolated verification revision. Do not run the commands below
against existing schemas. See the [cutover restrictions](audit-ordinal.md).

Nishanth's owner-led technical self-review with Codex covers the N02 schema and
the FastAPI dependency boundary. Independent review by Monish is deferred.
This work runs locally with synthetic data. Full G05 integration remains open.

## Environment and isolation

The existing Oracle-signed Windows MySQL Community Server 8.0.44 passed the
tests below. The installation, server settings and service were retained.
[MySQL's release notes](https://dev.mysql.com/doc/relnotes/mysql/8.0/en/)
mark April 2026 and 8.0.46 as the end of the 8.0 line.
[Oracle's January advisory](https://www.oracle.com/security-alerts/cpujan2026.html)
includes 8.0.44 among affected versions. Keep this instance restricted to local
synthetic work. A patched 8.4 LTS release is preferred for deployment and
requires separate migration, driver, regression and recovery testing.

N03-F01 is resolved at the observed Windows Firewall policy boundary. After
explicit approval, only the two inbound TCP allow rules for 3306 and 33060
were disabled. All profiles remained enabled with default inbound block.
Effective application, service, interface and address filters showed no
remaining exception for this server. The independent XAMPP rule was preserved.
Both ports still listen on the wildcard address `::`. A policy or installer
change could restore exposure. Recheck active policy after changes and suspend
use if isolation becomes uncertain. Original settings are retained privately.

IPv4 and IPv6 loopback TCP checks succeeded on both ports. Authenticated
application and migration sessions use only `127.0.0.1:3306`. The local
Workbench connection path remains available. A GUI login and an independent
external reachability test were outside this verification. No active remote
clients were observed during review. Infrequent remote users might still be
affected. No firewall changes for FastAPI, VPN or router changes were made.
Transport certificate validation was not established.

Monish's future React application and hospital-local clients should reach
FastAPI over approved private networking with authenticated, authorized HTTPS.
Keep database credentials on the backend laptop. Never expose either MySQL
port to support clients. External API access requires separate integration.

## Local setup

Before provisioning, confirm loopback connectivity, isolation, resource
reserves, server provenance and unused schema and account names. Stop on a
collision. Have the administrator use a protected local prompt and generate
separate random credentials with `caching_sha2_password`. Create only
`careledger_pro` and `careledger_pro_test` with utf8mb4 and utf8mb4_0900_bin.
Verify `CURRENT_USER()`, `DATABASE()` and `SHOW GRANTS` for each role.
These are the observed grants, each at host `127.0.0.1` with four simultaneous
connections maximum, global USAGE only and no grant option. Escape schema
underscores in grant patterns when partial revokes are off.

| User | Schema | Privileges |
|---|---|---|
| clp_runtime | development | SELECT |
| clp_test | disposable test | SELECT, INSERT, UPDATE |
| clp_migrate | both project schemas | SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, DROP, INDEX, REFERENCES |

Keep each role in a separate restricted, ignored dotenv file. Limit filesystem
access to the owner and SYSTEM. Each file holds DB_NAME, DB_USERNAME and
DB_PASSWORD. Never include a credential in a command, URL, log or Git file.
Use the development name in the migration file. Alembic also requires an
explicit target. Keep migration credentials out of the API process. The
[template](../../.env.example) documents nonsecret defaults.

Use the [backend environment](../../backend/README.md). From `backend` in
PowerShell, supply paths to the protected files through the named variables.
The examples assume an already provisioned and verified local server.

```powershell
$python = '..\.venv\Scripts\python.exe'
$env:CLP_MIGRATION_ENV = (Resolve-Path '<protected migration file>').Path
& $python -B -m alembic -x database=careledger_pro_test upgrade head
& $python -B -m alembic -x database=careledger_pro_test current
& $python -B -m alembic -x database=careledger_pro upgrade head
& $python -B -m alembic -x database=careledger_pro current
Remove-Item Env:CLP_MIGRATION_ENV
```

Only for an explicitly disposable, empty test environment, the destructive
cycle uses `& $python -B -m alembic -x database=careledger_pro_test downgrade base`
followed by the test upgrade above. It drops all domain tables and their data.
Development downgrade is refused. MySQL DDL can commit implicitly. If a
migration fails, stop, inspect the revision and actual definitions and review a
repair before retrying. Never stamp around a failure or drop pre-existing data.
No startup DDL, create_all or automatic migration path is present.

```powershell
& $python -B -m pip check
& $python -B -m pytest -q -p no:cacheprovider tests
$env:CLP_TEST_ENV = (Resolve-Path '<protected test file>').Path
$env:CLP_RUNTIME_ENV = (Resolve-Path '<protected runtime file>').Path
& $python -B -m pytest -q -p no:cacheprovider mysql_tests
Remove-Item Env:CLP_TEST_ENV
& $python -B -m uvicorn app.main:app --env-file $env:CLP_RUNTIME_ENV --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers
```

The last command is an optional local launch. Stop it with Ctrl+C. Use a clean
environment without conflicting DB variables. CLP_RUNTIME_ENV is a **path**
used by tests. The app reads DB settings from the process or ignored root
`.env`. The explicit Uvicorn option loads those settings for this launch.
Tests use in-process ASGI and open no HTTP listener. Missing test files fail
the explicit suite. Tests use fresh identifiers, roll back isolated cases and
leave small committed synthetic fixtures in the disposable schema to verify
persistence. Monitor disk usage before repeating.

## Model inventory and parity

[Declarative mappings](../../backend/app/db) share one registry. Relationships
use explicit primary and foreign keys without cascading deletes.

| Module | Domain tables |
|---|---|
| identity | users, hospitals, hospital_memberships |
| training | training_profiles, training_sessions, session_hospitals, training_rounds, round_participants |
| models | model_updates, global_models, round_manifests, round_manifest_entries, merkle_proofs |
| operations | idempotency_records, audit_events, audit_checkpoints, audit_checkpoint_entries, background_jobs |
| ledger | blockchain_signers, outbox_events, blockchain_transactions |
| evaluation | evaluation_runs, evaluation_metrics |

[Revision 0001_n02](../../backend/alembic/versions/0001_n02.py) freezes
[the N02 SQL](../schema.sql) with the cyclic round base FK added last. Both
empty schemas upgraded to head and stayed there on repeat upgrade. Test
downgrade to base and re-upgrade passed. Only the test schema was cycled.

The offline comparison checks each column, key, index and predicate against
the SQL and compares every upgrade statement to the reference. For the live
comparison, the empty test schema was reused sequentially. Capture the migrated
SHOW CREATE TABLE output and named CHECK clauses, downgrade to base, apply
the reference SQL once, compare, remove only the empty reference objects in
dependency order and restore via Alembic. All 23 definitions and 53 clauses
matched on the same engine before and after. This was a one-time verification.
Alembic is the sole executable history for normal setup.

Inspection on both schemas verified 23 domain tables, 234 columns, 23 primary
keys, 28 alternate unique keys, 26 secondary indexes (77 indexes total),
32 FKs including column order and 53 enforced checks. No extra supporting
indexes were needed. Each schema also has one alembic_version table.
Comparisons account for INTEGER rendered as int, type casing, defaults
reported as strings, SQL NULL and engine formatting of identifiers and
expressions. InnoDB, collation, unsigned types, nullability and DATETIME(6)
match. Public UUIDv4 values use network byte order in BINARY(16), SHA-256
values use BINARY(32), and short inputs fail before padding. Aware timestamps
round-trip in UTC. Audit metadata retains exact bytes. A synthetic JSON
payload survived storage and JSON_EXTRACT. N02 has no native JSON column.

## Runtime and verification

A lifespan owns one lazy synchronous engine. Pool size is two, overflow zero,
checkout two seconds, connect three seconds, read and write five seconds
each, recycle 900 seconds and pre-ping enabled. Use one process initially.
Each connection checks the schema, effective account, strict mode, FK and
unique enforcement. Session settings use UTC, READ COMMITTED, two-second
InnoDB lock waits and four-second metadata lock waits. Global settings remain
unchanged. Use a separate Session per request. The sync dependency closes it.
Use explicit session.begin() or Database.transaction() for commit and rollback.
Keep the whole blocking unit of work in a worker thread. Never blindly retry
an uncertain commit. Bound parameters, URL.create, hidden parameters, disabled
SQL echo and sanitized HTTP failures limit exposure.

GET `/api/v1/health` stays UP. GET `/api/v1/health/ready` checks the sole
revision and all required InnoDB table names off the event loop. It returned
200 DEGRADED when compatible, 503 NOT_READY on missing credentials, simulated
driver failure, a different expected revision or exhausted pool, then recovered.
The N01 healthy-core regression supplies a controlled healthy dependency. The
real test exercises the actual runtime account. Full READY awaits training and
later dependency checks. Detailed drift detection belongs to the parity suite.

Python 3.12.3 ran SQLAlchemy 2.1.10, Alembic 1.20.1, PyMySQL 1.2.4, Mako
1.4.3, MarkupSafe 3.0.4 and cryptography 51.0.1 with FastAPI 0.168.5,
Pydantic 2.14.4 and pytest 9.2.0. Existing packages were reused. pip check
and inspected RECORD hashes passed. This focused review leaves full dependency
and N14 security testing open. The final combined run passed 46 N01 regressions,
12 new offline checks and 27 live cases in 6.91 seconds with zero failures,
skips or blocked tests. Three earlier assertions expected only MySQL 1452.
The restricted role returned generic FK rejection 1216. Tests now recognize
both codes. No privilege was widened.

## Acceptance coverage

The [69 specifications](../tests/acceptance-cases.md) describe workflows.
**SQL** means the stated database case ran. **Partial** identifies the executed
database portion and the remaining work. **Later** requires a service or
external capability. No database-only case was blocked. Service and external
steps are outside database-only verification. IDs in ranges are inclusive.
See [live tests](../../backend/mysql_tests) and the [transaction plan](transactions.md).

| IDs | Classification | Evidence and boundary |
|---|---|---|
| I01–I02 | Partial | Normalized login and hospital duplicates, case checks and duplicate public ID rejected. Input normalization awaits services. |
| I03 | SQL | Missing user, missing hospital and second membership rejected. |
| I04–I06 | Later | Token invalidation, site authorization and post-freeze pause. |
| T01 | Partial | Receipt committed and read through a different connection, conflicting PK rejected. Command replay after restart remains open. |
| T02 | Partial | Duplicate enrollment and fourth slot rejected. Exact active roster and administrator checks await N08. |
| T03–T04 | SQL | Duplicate round attempt and both cross-session roster violations rejected. |
| T05–T06 | Partial | Stale version affects zero rows and two accepted inputs cannot freeze. State machine and deadline behavior await N08. |
| T07 | Later | Startup command replay across restarts. |
| T08 | Partial | Missing reason or resume state rejected. Guarded state change applied once. Recovery logic remains open. |
| T09–T15 | Partial | Direct targets 0, 101 and NULL rejected. 1, 50, 51 and 100 accepted. N08 command path pending. |
| T16–T17 | Partial | Required count 2 and 4 rejected, 3 accepted. Command validation pending. |
| U01–U03 | Later | Submission HTTP responses, lost response recovery and fingerprint conflicts. |
| U04 | Partial | Unique slot and final contribution race checked. HTTP replay pending. |
| U05 | Partial | Missing predecessor and misnumbered round rejected. Client version and digest checks pending. |
| U06 | Later | Feature and configuration matching. |
| U07 | Partial | SQL rejects zero and 10,000,001, accepts 10,000,000. Submission handler pending. |
| U08–U09 | Later | Immutable storage and reconciliation. |
| U10 | Partial | Both metadata paths reject 0 and 16,385 bytes. Actual file validation pending. |
| U11–U14 | Later | CLM1 length 50 + 8d, d at most 1,024, byte validation, multipart limits and profile-specific eligible sample limits. |
| M01–M02 | SQL | Duplicate version and producing round rejected. |
| M03 | Partial | Wrong session rejected. Same-session version equality still needs service enforcement. |
| M04 | SQL | Initial version without producer accepted. Both inverse combinations rejected. |
| M05–M06 | Later | Trusted evidence, byte integrity and quarantine. |
| R01 | Partial | Incomplete freeze denied and single manifest key tested. Parallel second and third submissions with cutoff need N08. |
| R02 | Partial | Two connections contend on operation key. Bounded 1205 timeout then 1062 duplicate after commit. Scheduler pending. |
| R03–R04 | Partial | Two connections, expired job and outbox leases, one winner, stale owner or generation affects zero rows. Full worker side effects pending. |
| R05 | Partial | Injected error and constraint failure both roll back multi-record changes. Model, proof and intent service transaction pending. |
| R06 | Partial | Duplicate chain and event with changed bytes rejected. Dispatch pending. |
| R07 | Partial | Guarded single pending sequence and competing reservation tested. Send timeout and recovery pending. |
| R08–R10 | Later | Ledger reconciliation, rejection and crash recovery. |
| R11 | SQL | Two NULL hashes allowed. Duplicate non-NULL digest rejected within a chain. |
| R12 | SQL | Lock first row, select second using SKIP LOCKED on another connection, recover first after release. |
| R13 | Partial | Interleaved parent lock, shuffled contributions, ordered triple, one manifest, job and final update after reconnect. Digest is synthetic. Production freeze and replay pending. |
| R14 | Partial | Duplicate submission and reused leaf rejected. API disclosure controls pending. |
| R15 | Partial | Exact 4,096 bytes retained, 4,097 rejected. Signature and dispatch validation pending. |
| R16 | Partial | Empty, non-ASCII and oversized signer IDs, zero and unsafe sequences rejected. Upper cursor accepted. Signature decoding pending. |
| R17 | Partial | Duplicate signer sequence and invalid pending slot rejected. HALTED recovery pending. |
| R18 | Later | Trusted outcome reconciliation and stable envelope reuse. |
| A01 | Partial | Foreign update and proof without leaf rejected. Path verification pending. |
| A02 | SQL | Second checkpoint membership rejected. |
| A03 | SQL | Runtime DELETE denied on disposable update and audit evidence. A separate rollback-only migration-role probe confirmed restrictive audit FK rejection. |
| A04 | Later | Checkpoint digest reconciliation. |
| A05 | SQL | Duplicate metric rejected and savepoint rolled back the entire pair. |
| A06 | Partial | Zero and undefined with reason retained separately. Missing reason and nonfinite values rejected by SQL or driver. Import validation pending. |
| A07 | Partial | Missing external provenance rejected for centralized scope. Profile matching and privacy validation pending. |
| A08 | SQL | Exact UUID and digest bytes, short-value rejection and case-distinct signer identities verified. |

## Resource observations and handoff

Decimal MB, sampled Windows working sets and file allocation at verification.
The shared MySQL processes started at 84.23 MB, reached 163.17 MB during
migration and 222.40 MB in the final suite. The Python test worker peaked at
101.85 MB on that run and 115.72 MB on an earlier failing run. The final
launcher and worker reached 106.32 MB together. Their simultaneous sum with
both shared MySQL processes reached 328.59 MB. Available RAM stayed at or
above 5,352.59 MB at observed test checkpoints. Final Python CPU time was
4.734 seconds over 9.484 seconds including startup. No reliable temperature
reading was available. These are samples, not continuous system maxima.

The workspace including private runtime files and Git occupied 1,104.65 MB
before changes and 1,104.82 MB after tests before documentation and commit.
The existing environment used 64.96 MB including the earlier 12.37 MB
dependency increase. DB mapping, Alembic and live test directories allocated
53,448, 33,288 and 40,960 bytes respectively. Each schema's 24 tablespaces
allocated 4,194,304 bytes at measurement. The 1,277,952 bytes per schema
reported by InnoDB for data and indexes are included in that footprint.
Shared binary logs, redo, temporary space and other server overhead cannot
be isolated to this task. The measured subtotal leaves approximately 1,887 MB
against the preferred 3,000 MB budget. Keep 1,000 MB free on each volume
and in available RAM. No additional software, monitoring agent or paid service
was required. No long-running application or worker was started.

Server restart, crash recovery, power loss, partial DDL recovery and production
capacity remain unverified. For N04, keep the 32 KiB request limit, scoped
authorization, receipt fingerprints and safe retry handling open. Review
minimal write grants before enabling any writes. N03 provides no business
routes or account management. C-FIX-03 gains connection-level receipt
persistence only. Retain C-FIX-01 distribution, 02 canonical interoperability,
04 deactivation recovery, 05 trusted RPC and 06 local inference. Preserve
[the seven N01 follow-ups](../README.md), all N09-A limitations, including
recovery and key custody, and [outstanding shared reviews](../../docs/outstanding-verifications.md).
The G05-F01 SQL boundaries passed. The 40-module count and pending full
integration remain unchanged.
