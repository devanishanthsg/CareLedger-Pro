# N05-C · Authentication contract proposal

**C1 with R1 owner decisions and the R2 audit correction · joint approval pending.** Review against
[develop 40177aa](https://github.com/devanishanthsg/CareLedger-Pro/tree/40177aaa2e34bfd990e3da976b5aa333746462b8).
See the [owner register](n05-c-frontend-handoff.md) for conditions. The three
operations below are absent from the application. No account, grant, migration,
credential or network change accompanies this proposal.

[Frontend and decision register](n05-c-frontend-handoff.md) · [Acceptance and threats](n05-c-endpoint-acceptance.md)

## Evidence and reuse

**PREVIOUSLY APPROVED** by Nishanth within the internal scope only —
[PR #8 and its integration record](n05-b-integration.md), including Argon2id,
short-lived JWTs and live identity checks. Preserve [project boundaries](project-baseline.md),
the [40-module tracker](module-tracker.md) and N06 resource authorization.
**REQUIRES JOINT APPROVAL** for wire behavior under the [change process](../contracts/README.md).

The [registry](../contracts/contract-registry.md) indexes G03-N. The original
brief was available for review outside Git. A ratified shared schema was not
found. C01 §8 proposes v1 and opaque IDs. C02 §9 illustrates errors. C03 §10
proposes login and me and asks whether to include logout. C04 §11 separates
permissions. C11 §19 lists business commands. C25 §31 concerns persistence.
C28 §34 covers UI states. C29 §35 covers health. None establishes approved
authentication JSON examples. C22 audit encoding remains a separate dependency.

**IMPLEMENTED AND VERIFIED** in N05-B, based on the integrated evidence.
The table distinguishes the existing interface from future adaptation.

| Capability and source | Existing coverage | Reuse or gap |
|---|---|---|
| [Passwords.hash, verify, _normalize](../backend/app/auth/passwords.py#L42-L90) | [Bounds, NFC, salts and mismatch](../backend/tests/test_auth_passwords.py#L15-L57) | Reuse directly. Never trim, truncate, persist plaintext or log input. |
| [Verifier checks and upgrades](../backend/app/auth/passwords.py#L51-L100) | [Cost and corrupt verifier tests](../backend/tests/test_auth_passwords.py#L58-L83) | Reuse _parameters, needs_upgrade and matches_policy internally. Argon2id v19, 16-byte random salt, 32-byte tag, 255-character PHC ceiling, 19,456–65,536 KiB, 2–4 passes and one lane. Rehash writes deferred. |
| [Async _run](../backend/app/auth/passwords.py#L14-L39) | [Cancellation and saturation](../backend/tests/test_auth_passwords.py#L85-L116) | Reuse the process-wide slot. Add admission before DB work. |
| [AccessTokens construction, issue and validate](../backend/app/auth/tokens.py#L69-L128) | [Token profile, expiry, claims, tampering, config](../backend/tests/test_auth_tokens.py) | Reuse the codec. Inject protected settings at startup. No second JWT parser. |
| [IdentityReader.credential, current, resolve](../backend/app/auth/identity.py#L47-L115) and [Database.sessions](../backend/app/db/engine.py#L56-L83) | [Live rotation, revocation, site and pool](../backend/mysql_tests/test_auth_live.py) | Reuse projected reads and live checks. Add a transaction-bound guarded writer for logout only after approval. |
| [Authentication.sign_in and authenticate](../backend/app/auth/identity.py#L118-L150) | [Generic denial, state races, outage, route exclusion](../backend/tests/test_auth_identity.py) | Reuse dummy verification, off-loop operations and fresh reads. Adapt issuance to return validated expiry alongside token. Principal alone lacks expiry. |
| [Failure types](../backend/app/auth/__init__.py) and [C02 handlers](../backend/app/core/errors.py) | [Errors](../backend/tests/test_errors.py) and identity tests | Add static authentication mappings, allowed headers and cache policy. Preserve generic denials. VerificationError currently includes operational failures. Separate mismatch from internal outages safely before exposure. |
| [Settings](../backend/app/core/config.py), [factory](../backend/app/main.py), [bounded admission](../backend/app/middleware/body_limit.py) | [Configuration](../backend/tests/test_config.py), [body](../backend/tests/test_body_limit.py), [health](../backend/tests/test_health.py) | Reuse FastAPI lifecycle, C02, UUID correlation and bounded routing. Add explicit auth configuration, strict bodyless handling, abuse limits and approved CORS delta. |

## Wire contract · PROPOSED

L, M and O refer to login, me and logout. All examples are synthetic,
unprovisioned and unusable. No optional fields, query parameters, cookies,
client-supplied identity, idempotency keys or additional credentials.
Reject unknown inputs. Accept JSON responses without content negotiation.
All application responses including errors carry `Cache-Control: no-store`,
`Pragma: no-cache` and a fresh server-generated UUIDv4 `X-Request-ID`.
JSON uses UTF-8 and `Content-Type: application/json`. No redirect, Set-Cookie
or identity-bearing URL. Keep the [existing request middleware](../backend/app/middleware/request_context.py).
Never capture secrets in access logs, tracing, validation details or diagnostics.

| Operation | Request and identity | Success | Applicable errors | Evidence to require |
|---|---|---|---|---|
| L · `POST /api/v1/auth/login` | Public credential exchange, no Authorization. One JSON object below. | 200 token response only | 400, 408, 413, 415, 422, 429, 500, 503 | L1–L6, R1–R4 |
| M · `GET /api/v1/auth/me` | One bearer, zero bytes, no Content-Type | 200 live identity below | 400, 401, 408, 413, 415, 500, 503 | M1–M5 |
| O · `POST /api/v1/auth/logout` | One bearer, zero bytes, no Content-Type | 204 after commit, no content or Content-Type | 400, 401, 408, 413, 415, 500, 503 | O1–O6 |

Preserve framework routing and existing 404/405 outside valid method/path pairs.
Apply the same bounded byte reader before parsing, including on M and O.
Implement a bodyless variant compatible with the factory's BoundedJSONRoute
check for POST. Do not rely on FastAPI ignoring bodies on GET. Check framing
first, then media and size while reading, then schema and credentials. Apply
cheap source/global admission for L before parsing. The common byte cap is
32,768 including actual chunks. Idle 5 s, total 10 s. Reject non-identity
encoding. For M/O reject Content-Type with 415, any nonempty bounded body
without it with 400. Header and aggregate server byte limits need separate
transport configuration. Upstream rejection may lack C02 or a request ID.

### L · Credential exchange

Require one application/json media declaration, optional UTF-8 charset only.
Require both fields as strings. Reject duplicates, nulls, coercion, blank login,
extra keys, empty body, invalid UTF-8, invalid JSON or excessive structure.
Login is 1–64 printable ASCII characters excluding spaces, lowercase via
normalize_login. Password is at most 256 code points before NFC, then 15–128,
no surrogates. Preserve whitespace, reject empty, never case-fold. These rules
match the internal verifier. Password quality checks belong at provisioning.

**D01 proposed precedence within application handling.** After route selection
and pre-body admission, apply the first applicable rule. Do not read on early
rejection. Transport failures outside the application may preempt these rules.

1. Ambiguous framing, invalid or repeated length, conflicting transfer encoding,
   forbidden query or extra credentials → 400. A valid declared length over
   32,768 → 413. Reject an unsupported or repeated media/encoding declaration,
   or known nonempty body without Content-Type → 415.
2. During bounded receive, stop on the first timeout (408), observed overflow
   (413) or inconsistent framing (400). For an undeclared length, the first
   nonempty chunk without Content-Type fails 415 before buffering. Empty input
   with absent or valid media → 422. Disconnect ends processing without issue.
3. Strict UTF-8 and JSON first, rejecting duplicate decoded keys before object
   binding. Retain the reader's depth 32 and 1,024 structural-entry caps.
   Require exactly the two fields and strict string types. Null, coercion,
   extra keys, invalid Unicode or bounds → the same 422. Then charge the
   normalized name, reserve work, and verify credentials. The current reader
   checks media before framing. Pin combined failures in L3 before exposure.

Use the same code-point counting, NFC and full-value comparison for initial
provisioning and verification, including significant whitespace. Keep N05-B
Argon2id v19 verifier bounds above, including older accepted costs, without
rewriting them. No legacy fallback, rehash or new screening at sign-in.
Preflight any existing credential policy outside this task. A stored hash
cannot prove the original plaintext followed the length or NFC policy.

```json
{"username":"hospital_demo","password":"<synthetic-input-only>"}
```

```json
{"access_token":"<nonfunctional-placeholder>","token_type":"Bearer","expires_in":900}
```

Return only an opaque compact access token string, literal Bearer and an
integer lifetime in seconds from issuance. The server enforces absolute
expiry. Do not infer identity from the response. Immediately call M.
Allow provisioned ADMIN, HOSPITAL_USER and HOSPITAL_SERVICE through the same
backend checks. Service secrets belong in protected machine clients only.

Read by normalized login, release session, verify off-loop and reread current
state before issue. Unknown, disabled, missing or invalid membership and
malformed verifier take the dummy path. Match the current cost and avoid
short-circuiting based on account existence. Compare account, version,
credential and site snapshots. A mismatch denies this attempt. No transaction
spans hashing. No last-login or rehash write. D12 separately addresses evidence. Each successful exchange can
issue a new token. Do not retry transparently or cache login responses.

### M · Verify current identity

```json
{"user_id":"f4311ea9-3ada-4db6-bb1c-889bdd11517e","role":"HOSPITAL_USER","hospital_id":"ee100292-0559-4753-9881-d36c2c398f28","expires_at":"2030-01-02T03:19:05Z"}
```

All four fields required. Canonical lowercase UUIDv4 strings, current role
enum as above, hospital_id null only for ADMIN, otherwise the current public
hospital UUID. expires_at is validated exp formatted UTC to seconds with Z.
For the M adapter, extend the verified service result to carry signed expiry
alongside Principal. Never decode without validation or derive expiry from
the configured lifetime at lookup time. Subject and Principal both omit expiry today.
Carry `exp` from the single verified decode and recheck after a slow read
before returning success. No username, separate principal_type,
status flag, internal IDs, versions, hashes, patient data or permissions.

Verify first, then run one short fresh read of user and affiliation. No writes.
Return success only for active users with valid live affiliation. ADMIN has no
membership. Either hospital role needs one ACTIVE membership and active site.
Use live values on every request. Reject inconsistent or revoked state.
Permanent site binding and immutable role are service invariants. A privileged
change or disable/reactivate must increment the version atomically. Without
that update the reader cannot detect every historical change. Never authorize
business operations from M, UI state or token claims. N06 owns those decisions.

### O · Sign out the account everywhere

**D07 conditional on [D12](n05-c-d12-authentication-audit.md).** Nishanth chose
account-wide invalidation for the MVP. Label it **Sign out on all devices**.
Fail closed until the guarded transaction and audit are authorized.

1. Validate signature and time, then in a short READ COMMITTED unit lock the
   user by public UUID for update. Recheck site and membership using shared
   locking reads in [N02 order](../database/docs/transactions.md). Recheck
   expiry, active state, exact version and credential cutoff under the guard.
   The current reader opens its own sessions. A read outside the unit cannot
   stand in for this check.
2. Guard both version counters against unsigned overflow. Compare the observed
   version and state, increment token_version and state_version once, update
   updated_at in UTC and require one affected row. Leave credential_at alone.
   Insert the required audit event in the same transaction. Commit before 204.
3. On conflict re-evaluate current state. A stale bearer gets 401. A counter
   exhaustion or failed invariant is a safe 500. A dependency failure gives
   503. Roll back known failures. On lost acknowledgement the result is unknown.
   Never promise revocation without confirmation. Clear local state in all cases.
4. Every pre-increment token for the account fails the next live check on every
   device. Copies remain on other computers. Already-authorized in-flight work
   may finish. Concurrent logout requests yield one increment and one 204,
   then 401 for stale callers. A replay loses access and cannot increment again.
   No stored C11 receipt, no automatic retry with fresh credentials.
   A login spanning the change fails its snapshot comparison or yields an
   old-version token rejected at M. A fresh login observing the new version
   can succeed. No per-device logout, refresh, blacklist or session table.

## Token and header profile

**IMPLEMENTED AND VERIFIED** internally. **PROPOSED** for C03 adoption.
Keep the exact nine signed claims. No optional or extra claims.

| Name | Required type and meaning |
|---|---|
| sub | Canonical UUIDv4 string identifying the public user |
| jti | Fresh canonical UUIDv4 token identifier. No denylist |
| iss / aud | Exact single strings. Propose `careledger-pro` and `careledger-api`, no arrays |
| iat / nbf | UTC integer epoch seconds, nonnegative and equal |
| iat_us | Integer 0–999999 fractional part of iat. Required to compare DATETIME(6) |
| exp | Integer epoch seconds, strictly later than iat by at most configured TTL |
| ver | Positive integer less than 2^64, exact users.token_version. Treat as opaque in JS |

**D04 reconciliation.** G03-N §10 requests a profile without fixing claim
names or values. Earlier five-minute advice was a candidate. Nishanth
conditionally chose 900 seconds and zero tolerance for C1, without refresh.
The [codec](../backend/app/auth/tokens.py#L89-L126) issues exp = iat + 900
under that configuration and accepts a positive lifetime up to that bound.
The proposed response reports nominal lifetime from issuance. Whole-second
rounding and transmission reduce remaining time. The proposed issuer and
audience still require agreement. No joint C03 replacement is implied.
Map the database token_version to `ver`, keep `iat_us` for the UTC cutoff,
and derive role and site live. No alias claims or optional alternate profile.

Keep `ver` as the only token version claim. No role or
principal_type claims. The client treats the token as opaque. Exact protected
header alg HS256 and typ at+jwt. Require canonical segments, unique JSON keys,
fixed algorithm independent of input, a valid signature, every claim, zero
skew for C1, fail at now ≥ exp or future issuance and reject before nbf.
Internal limits are 1–900 seconds and 0–30 seconds tolerance. Propose the
[template](../.env.example) lifetime **900 seconds** pending joint approval.
The shorter five-minute alternative reduces replay time but requires more
logins. UTC iat plus iat_us must be at least credential_at, with equality
valid only when ver and live state match. Never apply skew to revocation.

**REQUIRES NISHANTH APPROVAL** for operations. One trust boundary. Inject a
dedicated, cryptographically random 32-byte key as SecretBytes from restricted
operator storage. Fail closed on absent or invalid configuration. No template
fallback, browser distribution, source control, reused key or secret logging.
Validation cannot establish entropy. Plan a coordinated single-key cutover,
retire the previous key immediately, require all users to sign in again and
verify old-token denial. Stop issuance until all verifiers agree. No overlap
or dynamic kid lookup in this profile. Follow [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html#section-3).

For M/O send one `Authorization: Bearer <access-token>` field. Field name and
scheme case insensitive, one ASCII space, one nonempty compact value up to
4,096 ASCII bytes. Inspect raw field multiplicity before combining headers.
**D08 owner clarification relative to C1.** A single malformed credential,
including empty Bearer or bad spacing, gets 401 SESSION_INVALID. Use a bare
challenge for missing or unsupported credentials and invalid_token for a
malformed Bearer, oversize, unsigned, expired or revoked token. Reject
duplicate fields, comma lists, query tokens and mixed transports as 400
INVALID_OPERATION for ambiguous or prohibited request framing. Confirm this
boundary with Monish. Reject syntax and signature faults before SQL. Revocation
requires current state. No credentials in query, URL, cookies, diagnostics or client
storage. Transport-level header rejection may precede application handling.

## C02 response matrix · PROPOSED

Exact error fields only. The UUID equals X-Request-ID, generated afresh even
for a repeated attempt. No details, exception strings or field echoes.

```json
{"error":{"code":"AUTHENTICATION_FAILED","message":"Sign-in failed.","request_id":"c3051832-6330-4809-9629-e6845a770e21"}}
```

| HTTP / code | Applies and trigger | Exact public message | Client response |
|---|---|---|---|
| 400 INVALID_OPERATION | All, ambiguous framing, disallowed input or conflicting credentials | The requested operation is invalid. | Correct request |
| 400 AUTHENTICATION_FAILED | L, wrong password, unknown or disabled identity, invalid site or verifier, changed state | Sign-in failed. | Manual sign-in only |
| 401 SESSION_INVALID | M/O, missing, malformed or unsupported credentials or rejected bearer, including disabled identity | Authentication required. | Clear identity once |
| 403 ACCESS_DENIED | Future N06 authenticated denial only, none of L/M/O | Access denied. | Clear denied data, no login loop |
| 408 HTTP_ERROR | All, body timeout | The request could not be completed. | New deliberate attempt |
| 413 PAYLOAD_TOO_LARGE | All, declared or measured body over limit | The request exceeds the permitted size. | Reduce input |
| 415 HTTP_ERROR | All, unsupported media or encoding | The request could not be completed. | Fix media |
| 422 VALIDATION_ERROR | L, malformed JSON, unknown or invalid fields, empty body | The request contains invalid fields. | Fix fields |
| 429 AUTH_RATE_LIMITED | L, source, account or global rate exhausted | Try again later. | Honor Retry-After |
| 500 INTERNAL_ERROR | All, unexpected internal error | An internal error occurred. | Stop and use request ID |
| 503 DEPENDENCY_UNAVAILABLE | All, database, signing, required audit or verifier unavailable, L overload | A required dependency is temporarily unavailable. | Block protected UI, retry safely after recovery |

Use `WWW-Authenticate: Bearer realm="careledger"` on M/O 401. Append
`, error="invalid_token"` only when a supplied bearer failed. Use
`error="invalid_request"` on credential-related M/O 400 challenges.
No challenge for ordinary validation errors. 429 includes integer Retry-After
seconds. Capacity 503 includes Retry-After 1. Other 503 responses omit it.

**Explicit C02 decision D08.** G03 §9 associates invalid authentication with
401 and the earlier handoff suggested 401 for failed login. Nishanth approved 400
only for rejected JSON credential exchanges because L accepts no HTTP
authentication scheme to challenge. Keep 401 for protected resources.
This requires joint ratification before applying it. See
[HTTP challenge rules](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.2)
and [bearer errors](https://www.rfc-editor.org/rfc/rfc6750.html#section-3).
The current HTTPException handler maps by status, so a new 400 code requires
an explicit typed mapping. Preserve C02 headers through all error paths.

## Login admission and memory · PROPOSED, BLOCKING before exposure

Nishanth provisionally approved these local limits for one backend process.
Validate fairness with reloads and shared peers. These are full bursts with
continuous refill, not rolling ceilings. Update each gate atomically. At the
first gate check both budgets and debit both together on admission. A later
rejection never refunds an earlier gate. If multiple buckets are depleted
return the longest applicable delay. Fail closed with 503 on limiter failure.
Use an atomic in-process limiter and monotonic time. Count all attempts that
reach each gate, including successes, unknown names and disabled identities.
Apply the same rules and static replies regardless of account existence.

1. Before receiving L, charge global and socket-peer token buckets. Global
   capacity 30, refill one per 2 s. Source capacity 10, refill one per 6 s.
   Normalize IPs. Ignore forwarded addresses. Behind an approved proxy, require
   a pinned trusted immediate peer, stripped client headers and one verified
   address source. Reassess shared NAT and loopback fairness before rollout.
2. After bounded validation, charge a bucket for the normalized name, capacity
   5, refill one per 180 s. Use separate ephemeral keyed digests for source
   and account keys. Never use the JWT key or persist identifiers in metrics.
   Do not create entries before the earlier gates pass. A depleted bucket
   returns 429 with seconds until refill rounded up, minimum 1. Rejected
   attempts do not postpone refill. No permanent lock or attacker-set reset.
3. Cap each map at 1,024 entries. Expire after 15 minutes without admitted
   activity when fully replenished. Reclaim up to 16 expired entries per
   request using a rotating cursor. If full after cleanup, reject unseen
   keys with generic capacity 503. Do not evict active counters to admit churn.
4. Take one nonwaiting login permit before lookup and retain it
   through final worker cleanup. On disconnect, stop new work and suppress the response.
   Hold the permit until any SQL worker and native hash finish, even if the
   caller exits. Release exactly once on completion or failed submission.
   Keep the independent hash slot. Never double-acquire it. The existing
   default and dummy cost is Argon2id 65,536 KiB, three passes, one lane.
   Zero application waiters. Busy or lost dependency returns 503. Bound HTTP
   connections, headers and slow bodies upstream as well. Validate M/O
   headers before database work and bound protected-request admission separately.
   Do not turn the shared two-connection pool into a work queue.

| Active hashes | Argon2 working memory | Interpretation |
|---:|---:|---|
| 1 | 64 MiB | Current per-process maximum, one lane |
| 2 | 128 MiB | Theoretical across processes or changed limiter |
| 4 | 256 MiB | Theoretical, no concurrency increase proposed |

Exclude Python, executor, SQL pool, MySQL, network buffers and limiter state
from these estimates. Pre-hash database traffic needs independent bounds. Restart clears buckets. Multiple workers multiply limits and permit
evasion. Re-design before scaling. Review source contention, cold starts,
unknown-key churn and differences between old verifier costs and dummy cost.
No promise of equal timing. Retain [OWASP authentication guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
and require tests before choosing thresholds. No external limiter required.

## Persistence and first administrator

[Sanitized N03 privilege table](../database/docs/n03-integration.md#L49-L56)
and [integration evidence](n05-b-integration.md) document SELECT-only runtime,
and SELECT, INSERT and UPDATE in the isolated test schema. The R2 inspection
was read-only. Live evidence stays outside Git. Read R below
means documented runtime SELECT. Test grants confer no runtime authority.
Use [N02 tables](../database/schema.sql), [identity mapping](../backend/app/db/identity.py)
and [revision 0001_n02](../backend/alembic/versions/0001_n02.py). D12 identifies a proposed ordering migration. None is authorized.

| Operation and tables | Reads and purpose | Writes and minimum privilege | Evidence, additional access and status |
|---|---|---|---|
| L · users, hospital_memberships, hospitals | SELECT by normalized login, hash only on first read, then recheck current identity | None for exchange itself | R, no new read privilege. PROPOSED |
| Password verification | In-memory verifier obtained by L | None | IMPLEMENTED AND VERIFIED |
| M/O validation · same three tables | SELECT by public user ID, version, credential time and affiliation | None to validate | R, no new read privilege. PROPOSED |
| O · users | SELECT including guards. Lock user and shared affiliation rows | UPDATE only token_version, state_version, updated_at | R lacks UPDATE. BLOCKING, separate authorization |
| Optional cost upgrade · users | SELECT verifier and guarded state | UPDATE password_hash, state_version, updated_at only if later approved | R lacks UPDATE. DEFERRED. A credential change separately requires credential_at and version revocation |
| Bootstrap · users | Restricted SELECT id, public_id, account_role, username_norm for duplicate and existing admin checks | INSERT public_id, username_norm, account_role, password_hash, credential_at, is_active, state_version, token_version, created_at, updated_at | No bootstrap identity evidenced. BLOCKING, separate limited operator |
| Security evidence · audit_events | Actor lookup from verified state. No event history read needed for insert | INSERT required event fields only. No UPDATE or DELETE | R lacks INSERT. BLOCKING for O and bootstrap. See D12 for login policy |

**REQUIRES NISHANTH APPROVAL** for any grant or credential. Prefer a scoped
revocation writer or constrained reviewed procedure over general table UPDATE.
Verify exact column privileges, locking reads and negative permissions on the
target engine before enabling O. See [MySQL locking reads](https://dev.mysql.com/doc/refman/8.0/en/innodb-locking-reads.html).
Never substitute test, migration or DBA credentials. R2 proposes a separate
login evidence transaction before releasing the token. Current-user reads
remain read-only. No additional evidence or allocation rights are approved.
Review [D12](n05-c-d12-authentication-audit.md) before exposure. Require event schema, digest, actor, request UUID, UTC time, outcome,
minimal reason and retention agreement with N13. No token, password, verifier,
attempted username or patient information. O uses a verified actor. Bootstrap
uses SYSTEM with null actor_id. Mandatory event failure rolls back the change.

**D11 · architecture approved, execution withheld.** Nishanth alone runs a single-use local command during exclusive maintenance with
other writers quiesced. Require the intended environment and schema, normalized
login, operator change reference and hidden password entry twice. Require
approved password screening, no known/common or context-derived choice.
No CLI secret arguments, defaults, reusable fixture passwords, automatic
startup action or public registration. Use a restricted short-lived identity.
Screen normalized inputs against an approved offline list and project,
operator and name-derived choices. If screening is unavailable, stop.
Never send a password or derived verifier to an external service.

Hash with Passwords before the transaction. Serialize bootstrap operators
with one database-scoped named advisory lock on a dedicated connection,
zero wait, fail closed if unavailable. Confirm exclusive provisioning and
lock semantics independently. In one transaction recheck for any ADMIN
including disabled, or a colliding normalized name. Refuse duplicates and
never overwrite or reset. Generate UUIDv4, set ADMIN, active, both versions
1 and UTC microsecond account timestamps. No membership. Insert millisecond
C22 audit evidence atomically.
On error roll back, release the lock in finally and close the dedicated
connection. After uncertain commit inspect state and audit through an
authorized operator before retry. Repeat observes existing state and refuses
a second administrator. Disable the bootstrap path after success. Return
only a safe outcome and public ID. Ordinary T02 assumes an admin already
exists, so this one-time exception needs explicit approval.

Synthetic tests instead use random isolated users, ephemeral signing material
and rollback fixtures in the authorized test schema. Later N07 hospital
provisioning follows T02 with an authorized admin, exactly one active site
membership, separate service credentials and N06 enforcement. No live or
test user was created for this proposal. [D12](n05-c-d12-authentication-audit.md)
specifies the proposed audit boundary, held decisions and future proof.
