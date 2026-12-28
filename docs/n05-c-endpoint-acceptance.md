# N05-C · Threat assessment and endpoint acceptance

**PROPOSED · PENDING JOINT APPROVAL.** Future work against
[C1](n05-c-authentication-contract-proposal.md) and the
[frontend handoff](n05-c-frontend-handoff.md). No test in this plan was run
as part of N05-C. IDs identify scenarios, not a target test count.

## Inherited evidence

[PR #8 integration](n05-b-integration.md) recorded 280 passes in each R2 run,
including 30 real MySQL cases. Keep the 147 earlier cases, 28 password, 69
JWT, 33 identity and three live authentication cases. Reuse the existing
[password](../backend/tests/test_auth_passwords.py),
[token](../backend/tests/test_auth_tokens.py),
[identity](../backend/tests/test_auth_identity.py) and
[MySQL](../backend/mysql_tests/test_auth_live.py) tests for internals.
The future change must explicitly revise only affected route inventory
expectations with joint approval. Preserve negative assertions for every
unapproved operation. Do not silently delete or xfail the checks in
[test_health](../backend/tests/test_health.py) or the auth surface case.

## Threat and failure review

BLOCKING means a condition for exposing the affected operation. Existing
unit coverage reduces risk. It cannot demonstrate HTTP or browser integration.
DEFERRED controls must stay outside the release scope until separately approved.

| Threat | Existing control | Missing control and owner | Release status and evidence |
|---|---|---|---|
| Guessing | Argon2id | Normalized-account budget, N05 | BLOCKING L4 |
| Credential stuffing | Live account check | Per-source and global admission, N05/N14 | BLOCKING L4, R2 |
| User enumeration | Dummy check and generic exception | Uniform wire response and cost-profile review, N05 | BLOCKING L2 |
| JWT signature manipulation | PyJWT verifies signature | Require verified identity on all protected consumers, N05 | BLOCKING M2 |
| Algorithm confusion | Fixed HS256 and exact header | No adapter fallback or second decoder, N05 | BLOCKING M2 |
| Expired use | Expiry and issuance validation | Server boundary and stale-tab clearing, N05/M13 | BLOCKING M2, F3 |
| Revoked use | Version equality and credential cutoff | Guarded audited increment, N05/N13 | BLOCKING O1–O5 |
| Token theft | Bounded lifetime and live checks | TLS, script hygiene, no-store and response cleanup, N05/M13/N14 | BLOCKING F2–F5. Selective revocation DEFERRED |
| Disabled account or site | Live activation and membership checks | Atomic version advance on lifecycle changes, N05/N07 | BLOCKING M3, O5 before lifecycle exposure |
| Changed role or scope | Current DB role, immutable binding policy | Guard changes, clear stale data and enforce object access, N06/N07/M13 | BLOCKING M3, F4 for scoped operations |
| Hash exhaustion | Native semaphore and off-loop execution | Admission before SQL and shared capacity planning, N05/N15 | BLOCKING L5, R2 |
| Oversized inputs | Bounded reader and password/token limits | Bind routes and set independent HTTP header ceilings, N04/N05 | BLOCKING L3, M2, R1 |
| SQL injection | SQLAlchemy bound reads | Parameterized bootstrap and guarded writes, N03/N05 | BLOCKING B1, O3 |
| Signing key exposure | Redacted injected material, no defaults | Restricted key source, rotation and incident procedure, N05/N14 | BLOCKING B2 |
| Browser persistence | Preview memory only | Prohibit token copies and test reload, M13/N05 | BLOCKING F2, F3 |
| Database unavailable | Sanitized unavailable failure | Fail closed through HTTP, rollback and reconciliation, N03/N05 | BLOCKING L6, M4, O4 |
| Cross-origin misuse | Explicit origin and GET-only CORS | Exact origin, preflight and transport tests, N05/M13 | BLOCKING F5. Remote bind DEFERRED |
| Error leakage | Static C02, safe request logs | Redact new paths including downstream diagnostics, N05/N14 | BLOCKING L2, R1 |

## Future verification setup

After implementation authorization, use the existing venv and ASGI harness,
a controlled UTC clock, synthetic public UUIDs and ephemeral test-only keys.
Use active admin without membership, human and service hospital accounts at
an active synthetic site, disabled and suspended variants and an unknown
identifier. Vary one condition per case. Never use live credentials. Exercise
real writes only under [N03 test isolation](../database/docs/n03-integration.md).
Use short reversible fixtures, independent connections where visibility
matters and separately approved disposable evidence for commit tests.
Require pre/post privilege and revision evidence. Do not infer runtime write
permission from the test account. Keep raw headers, passwords, tokens, hashes,
SQL parameters and browser session data out of retained failure artifacts.

For every case check exact status, code and safe message against C1, JSON
shape without extra fields, cache headers and fresh request ID. Check no
unintended writes and return of every session and worker slot. For errors
compare body request_id with the header. Record case, revision, sanitized
observations, owner, decision and outstanding defects.

### L · Login

| ID | Setup and action | Required observation |
|---|---|---|
| L1 | Exchange valid mixed-case login, NFC-equivalent password, significant spaces and each eligible role | 200 with only access_token, token_type Bearer, expires_in 900. M confirms live identity. No automatic rehash or receipt. |
| L2 | Compare wrong, unknown, disabled, missing site, inactive membership and corrupt verifier with an otherwise valid body | Identical 400 AUTHENTICATION_FAILED except UUID. One bounded check per admitted attempt where verifier work is available. Verify dummy path and assess cost differences without claiming equal timing. |
| L3 | Omit, duplicate or add keys, use nulls, wrong types, empty bodies, invalid UTF-8/JSON and each exact username/password boundary ±1 | 422 for schema or JSON failures. Well-formed boundary requests reach verification. No truncation or credential echo. Exercise 400 framing, 408 timeout, 413 overflow and 415 media before SQL. |
| L4 | Use fake clock and a stub verifier. Exhaust source, global and normalized name independently. Compare known and unknown. Change forwarded headers. Advance to refill. | 429 and exact rounded Retry-After. No SQL or hashing past the applicable gate. No permanent lock. Source uses actual peer. Expiry and saturation stay bounded. |
| L5 | Hold an admitted stub job and submit another. Cancel the first waiter before native completion. Exercise map capacity. | Busy admission 503, Retry-After 1, no additional lookup for a busy login permit. Hash slot stays occupied until completion. Event loop and health responsive. |
| L6 | Fail first or second read, verifier infrastructure or signing service. Change credential or membership during hashing. Inject unexpected failure. | 503 for dependency failures, generic 400 on changed identity, 500 on unexpected failure. No usable token or leaked exception. |

### M · Current identity

| ID | Setup and action | Required observation |
|---|---|---|
| M1 | Use L result as one bearer for each role | 200 with exactly public user_id, current role, nullable hospital_id and validated UTC expires_at. No internal ID, username, verifier, version or unrelated metadata. |
| M2 | Omit header, use unsupported scheme, malformed, duplicate or comma-joined values, query-only token, invalid signature, unsigned, wrong algorithm/issuer/audience, expired at equality and oversized value | Missing/unsupported 401 bare challenge. Ambiguous input 400. Invalid token 401 invalid_token. No lookup for rejected credentials. Check 4,096/4,097-byte boundary with safe stubs. |
| M3 | Between L and M disable account/site, suspend membership, change version or advance credential time. Check authorized identity display change through a controlled double | Stale tokens 401. No trusted role from client. Fresh valid token resolves live state. Ensure reactivation with version advance cannot restore old access. |
| M4 | Remove DB availability in a controlled fixture or double | 503 with no stale identity. Restore the dependency and check recovery and pool return. |
| M5 | Send body, Content-Type, extra query, and cache revalidation headers | Reject forbidden inputs. No conditional replay of identity. Each valid read checks live state and sends no-store. |

### O · Logout

| ID | Setup and action | Required observation |
|---|---|---|
| O1 | Issue two tokens for one account on different clients and one for another. Log out with first token | 204 empty after one committed increment of both counters and one audit insert. Old tokens both get 401 at M. Other account unaffected. |
| O2 | Repeat O using either stale bearer, then sign in again | 401 on replay without mutation. Fresh login works under the new version. |
| O3 | Race two callers using independent connections and a controlled barrier | One 204 and one stale 401. One logical invalidation and audit. Bound predicates checked, no lost increment. |
| O4 | Simulate missing privilege, update failure, audit failure, overflow and lost commit acknowledgement | Known failures roll back. Dependency 503, exhausted counter 500. Ambiguous outcome reconciled independently. No false 204 or blind retry. |
| O5 | Interleave L recheck, O commit and an already-authorized operation | Old-version token fails next use. Fresh post-commit login succeeds. No promise of cancellation for work past authorization. |
| O6 | Apply M2 and M5 transport variants to O, including expired bearer and disallowed bodies | Same applicable rejection rules. No write on rejected input. |

### F · Monish's client and the joint browser review

| ID | Setup and action | Required observation |
|---|---|---|
| F1 | Parse L, malformed successes, M initialization and late M after logout | Fail closed on wrong shape. Only a valid live identity unlocks navigation. Never render service or demo access as human login. Stale responses ignored. |
| F2 | Inspect protected request creation, destinations, reload, second tab and browser stores | One bearer to the approved API only. No token in storage, cookie, URL or log. Reload and new tab start signed out. |
| F3 | Advance expiry, return 401 to simultaneous reads and exercise logout with success, timeout and revoked credentials | One sign-in transition. No silent refresh. Clear stale state on every exit. Confirm account-wide logout only after 204. |
| F4 | Simulate 403, 429, 500, 503 and lost network | No login loop on 403. Respect cooldowns. Hide stale data. Retry only safe reads deliberately. No automatic write replay or mock fallback. |
| F5 | Browser preflight from exact approved origin for JSON POST and bearer GET. Vary origin, port, method and header | Allowed OPTIONS returns 200 with the agreed headers, no auth execution or cookies. Invalid preflight 400, no usable unauthorized read. Verify exposed headers on errors. |

### R and B · Regression and operational gates

| ID | Action | Required observation |
|---|---|---|
| R1 | Capture sanitized logs and C02 for success and failure, timeout, overload and upstream rejection | No secret-bearing details. Correlation and cache requirements on all application replies. External failures handled without assuming JSON. |
| R2 | Use controlled stubs for busy slots and map churn. Sample RAM, disk, SQL pool and shutdown | One hash at a time, no unbounded queue, TTL cleanup, map caps, recovery after cancel, documented restart loss. Preserve 1,000 MB reserves. No stress load. |
| R3 | Compare factory inventory and OpenAPI across modes. Rerun health, readiness, request IDs, payload and error regressions | Add only approved paths. No signup, debug surface, N06 or extra contracts. C29 health semantics unchanged. |
| R4 | Repeat original suite plus approved additions, dependency consistency and genuine MySQL integration | Preserve coverage of all 280 historical cases including 30 MySQL cases. Separate new counts, skips, failures and unavailable evidence. Stop release on mandatory failure. |
| B1 | In authorized isolation only, simulate bootstrap races, duplicate login, existing disabled admin, rollback, audit failure and retry | One authorized admin maximum through bootstrap, no overwrite, no membership, transaction and audit atomic. Verify lock release and denial of unrelated writes. |
| B2 | Reject missing/weak keys. Rotate test key with coordinated replacement. Exercise configuration and log redaction | Fail closed. Old token rejected, fresh issuance verified. No leaked key. Reconfirm operator and secret custody before exposure. |

## Release sequence

1. **N05-C** records decisions. Resolve D01–D15 with both owners. Separate
   database and operator approval must precede any implementation relying on
   new rights. No test grant substitutes for runtime authority.
2. **N05-D** after fresh authorization, wire protected configuration and
   abuse controls first. Adapt existing services and error handling. Implement
   L/M and only approved O, bootstrap and audit work. If O lacks authorization,
   obtain explicit reduced scope or wait. Verify backend and real-engine gates
   before any live client. No network expansion implied.
3. **N05-E** verify the approved adapter with Monish, real browser transitions,
   transport, end-to-end behavior, negative cases and owner acceptance.
   No extra original modules. N06 owns role, object and site enforcement.

Keep the [six corrections](../contracts/corrections-register.md) open for
feature distribution, Python–Go interoperability, durable idempotency,
post-freeze site recovery, trusted RPC and hospital-local inference.
Retain [N01 and N09-A follow-ups](development-workflow.md), independent
human review, MySQL 8.0 lifecycle limits, 8.4 LTS, restart and recovery,
independent reproduction and external reachability, broader N14 checks,
research validation, full G05 and [other outstanding work](outstanding-verifications.md).
The two versus three hospitals and 20 versus 1–100 rounds differences remain
unresolved. Synthetic research only. No clinical or production certification.
