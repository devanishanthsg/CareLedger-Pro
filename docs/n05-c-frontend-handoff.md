# N05-C · Frontend review and joint decision register

**PROPOSED · PENDING JOINT APPROVAL · C1.**
[Wire contract](n05-c-authentication-contract-proposal.md) · [Future checks](n05-c-endpoint-acceptance.md).
Nishanth owns backend behavior. Monish owns React and hospital-local ML.
No implementation or partner sign-off follows from this handoff.

## What must change in live mode

Read-only comparison against [M15 at d24ce84](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend) and the [M13 handover](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/docs/m13-handover.md#L17-L21).
No connected authentication client, live identity lookup, credential persistence
or session restoration was found in the inspected routing and context path.
Actual browser execution and any unpublished frontend changes are NOT VERIFIED.

| Evidence on Monish's branch | Proposed live behavior |
|---|---|
| [LoginPage](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/src/pages/public/LoginPage.jsx#L7-L23) selects a demonstration identity without a password | Separate real login form. Permit password managers, prevent duplicate submission, clear password after each attempt. No role or site selector. |
| [DemoWorkspaceContext](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/src/context/DemoWorkspaceContext.jsx#L11-L36) selects a workspace and navigates in memory | A separate live provider owns the token and validated principal. Never map a demo selection to credentials. |
| [DemoRouteGuard](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/src/routes/DemoRouteGuard.jsx#L6-L10) redirects missing and forbidden previews. [AppRoutes](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/src/routes/AppRoutes.jsx) dispatches by workspace | Await current identity before rendering protected routes. Fail closed for unknown roles and service identities in React. Server authorization remains mandatory. |
| [Topbar](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/src/components/common/DashboardTopbar.jsx) uses local exit. [ErrorPage](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/src/pages/errors/ErrorPage.jsx) supplies a view | Distinguish local clearing from server-wide invalidation. Add C02 status handling, transient network and explicit expiry states. |
| [Architecture](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/docs/architecture.md#L90-L104) describes future adapters. [M15 integration](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/docs/m15/integration-handover.md#L7-L9) requires evidence clearing | Use explicit build mode. Keep fixtures outside production. Cancel stale requests and clear scoped results on every identity, study or site change. |

## State and transport · PROPOSED

- Cold start, new tab or reload → signed out. No silent refresh. The user must
  re-enter credentials, even if another tab is active. Never broadcast tokens.
  During ordinary in-tab navigation with an existing token, initialize with M.
- Submit → loading, disable submit. L success → hold token in private provider
  memory, call M before navigation. Validate exact fields, role/site consistency
  and UTC expiry. Enter authenticated state only after successful validation.
  Missing or inconsistent fields fail closed. Use a monotonically increasing
  client generation to ignore late results, including after account switches.
- Send only to the configured API origin over protected transport. For protected
  calls set one bearer header, omit cookie credentials and disable caching.
  Reject cross-origin redirects. Use expires_at for a local timer and recheck
  on focus. The server is authoritative. Clear on expiry or 401 and return
  once to sign-in. A different tab learns of logout on recheck or its next call.
- On 403 clear denied content and keep identity. On login rejection display a
  generic message. On 429 respect Retry-After. On offline, timeout, 500 or 503
  hide scoped data, stop polling and allow deliberate recovery via M if an
  unexpired token remains. No automatic mutation replay or simulated fallback.
  Treat missing C02, unreadable CORS replies and unknown schemas as failures.
- On logout capture the existing bearer for one request only, invalidate
  the UI generation, clear state immediately and discard the request copy
  on completion. Only 204 confirms all-device logout. 401 confirms this
  credential is unusable. Other devices may remain signed in. Other failures
  leave global status unknown. Offer sign-in again and explicit logout retry
  with a new session only after explaining its scope.

Memory limits durable exposure but active scripts can still steal tokens.
Avoid unsafe HTML, third-party scripts and secret-bearing telemetry. Browser
storage accessible to scripts increases exposure. If persistence becomes
mandatory, reopen the design for a server-held session and Secure, HttpOnly,
SameSite cookie with CSRF protection, credentialed origin controls, expiration
and revocation storage. This changes the trust model and needs separate approval.
See [OWASP session guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).

## Exact CORS delta · REQUIRES JOINT APPROVAL

[Settings](../backend/app/core/config.py) and [factory](../backend/app/main.py#L45-L58)
currently allow GET only. [Vite config](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/vite.config.js#L6-L7) binds
127.0.0.1. The [frontend README](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/README.md#L15) gives 5173 as usual.
No fixed running port was verified. Confirm the actual printed scheme, host
and port. Fail startup or adjust the explicit allowlist deliberately on drift.

| Setting | C1 candidate |
|---|---|
| Frontend origin | Keep only `http://127.0.0.1:5173` for isolated same-host synthetic development. No wildcard, localhost alias or automatic preview port. |
| Public client API base | Configurable `http://127.0.0.1:8000/api/v1` on the same host. Fail closed if missing in live mode. No secrets in build settings. |
| Methods | Change GET to GET and POST. OPTIONS handled by existing ApiCORS preflight without authentication. No new application OPTIONS route. |
| Request headers | Keep Authorization, Content-Type and existing Idempotency-Key for other commands. No auth operation uses the last header. |
| Exposed headers | Keep X-Request-ID and add Retry-After and WWW-Authenticate. No cookie credentials. |
| Preflight | Allowed origin, method and headers receive 200 with that exact origin and Vary Origin. Reject invalid preflight using existing 400 policy. A disallowed actual origin gets no matching allow-origin. CORS does not authenticate requests. |

[Browser preflight behavior](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
requires testing in a real browser. The GET-only policy cannot currently
admit the proposed cross-origin JSON POST.

**DEFERRED** two-laptop deployment. Monish's React and hospital ML clients
retain raw datasets locally. Nishanth's FastAPI, orchestration, blockchain
and MySQL remain backend-owned. Loopback on one laptop cannot reach the
other. A future approved private network requires an exact HTTPS API base,
trusted certificate and exact React origin, reviewed bind-address support
(currently loopback-only), access controls and failure handling. Authorize
only the private API listener or protected proxy. No internet exposure, VPN
installation, direct database connection or inbound MySQL ports. Native
clients require separate protected service credentials. No patient records
in claims, login data, fixtures, UI identity, errors or central logs.

## Joint gate · REQUIRES JOINT APPROVAL

All rows are proposals. No recorded joint adoption of these values was found.
For each owner record decision, reviewed revision, date, evidence and conditions.
A technical recommendation alone never closes a row. Review changes on both
sides under the [shared change process](../contracts/README.md).

| ID | Decision and evidence | Nishanth | Monish |
|---|---|---|---|
| D01 | L path, username and password schema, G03 §10 | Pending | Pending |
| D02 | L minimal token response, C1 L | Pending | Pending |
| D03 | M route and public identity fields, C1 M | Pending | Pending |
| D04 | Lifetime, claims, key lifecycle and expiry, C1 token profile | Pending | Pending |
| D05 | Memory-only token custody, M13 architecture | Pending | Pending |
| D06 | Reload and tab sign-in, M13 handover | Pending | Pending |
| D07 | O account-wide semantics, C1 O and C11 | Pending | Pending |
| D08 | C02 mapping, especially rejected login 400 versus 401 | Pending | Pending |
| D09 | Rate and enumeration controls, C1 admission | Pending | Pending |
| D10 | Process limits, queues and overload, C1 admission | Pending | Pending |
| D11 | Operator-only bootstrap, N02 T02 exception | Pending | Pending |
| D12 | Writer grants and audit conditions, C22 and C25 | Pending | Pending |
| D13 | Exact development origin and CORS delta above | Pending | Pending |
| D14 | API adapter and state transitions above, C28 | Pending | Pending |
| D15 | Protected cross-laptop access plan above | Pending | Pending |

**REQUIRES NISHANTH APPROVAL** for backend scope, key management, bootstrap
operator and separate privilege authorization. **REQUIRES MONISH APPROVAL**
for frontend assumptions, development origin and usability. Both must also
approve shared behavior. D15 can agree to defer deployment without enabling it.

## Copy-paste prompt for Monish

```text
CareLedger-Pro N05-C · C1 review for Monish

I am Monish, responsible for React and hospital-local ML. Perform a read-only
frontend compatibility review. Repository https://github.com/devanishanthsg/CareLedger-Pro.
Locate my existing checkout. Record its current branch and SHA, preserve all
work and inspect the current relevant frontend sources and handovers. Compare
with feature/m15-research-visualization at d24ce8422c3175d81ec211219b023b0a4dc292c3
where available. Use read-only Git or GitHub views. Integrated backend baseline
40177aaa2e34bfd990e3da976b5aa333746462b8 includes PR #8, internal auth only.
Nishanth's owner review does not constitute my approval.

Do not switch, edit, commit, push, install, start services, connect to MySQL,
attempt real login, change networking or implement any endpoint or frontend.
Do not request or disclose secrets. Report inaccessible sources as unverified.
No patient records or real accounts. The C1 proposal below is self-contained
and unapproved. All example values are fictional and inert.

Inspect LoginPage, DemoWorkspaceContext, DemoRouteGuard, AppRoutes, routeConfig,
DashboardTopbar, error views, Vite config, environment conventions, adapters
and integration docs. Identify actual persistence, storage, exit, guards, client
and session behavior. Keep the demo visibly separate. No mock fallback on
live failure. Review each decision D01–D15.

D01 POST /api/v1/auth/login, no bearer, strict UTF-8 application/json
{"username":"hospital_demo","password":"<synthetic-input-only>"}
Both required strings only. Printable ASCII username 1–64 without spaces,
lowercased by server. Password raw max 256 code points then NFC 15–128,
no trimming. No extra fields or duplicates. Body max 32,768 bytes.
D02 200 {"access_token":"<nonfunctional-placeholder>","token_type":"Bearer","expires_in":900}
No identity in login result. Clear password. Do not decode tokens for UI trust.
D03 GET /api/v1/auth/me with one Authorization: Bearer <access-token>, no body.
200 {"user_id":"f4311ea9-3ada-4db6-bb1c-889bdd11517e","role":"HOSPITAL_USER","hospital_id":"ee100292-0559-4753-9881-d36c2c398f28","expires_at":"2030-01-02T03:19:05Z"}
All required. Public UUIDv4s. ADMIN has null hospital_id. HOSPITAL_USER
and HOSPITAL_SERVICE require an active site. Never admit service identities
to a human workspace. Role and site come from current server state. N06
must enforce permissions. No signup, switcher, patient data or internal IDs.
D04 Opaque HS256 access token, 900 seconds, zero skew, issuer careledger-pro,
audience careledger-api. Exact internal claims sub, jti, iat, iat_us, nbf,
exp, ver. No role claim. Maximum 4,096 ASCII token bytes. Server checks
expiry, account version, credential cutoff, status and membership each time.
D05 Per-tab memory only. No storage, cookies, URLs, caches, logs or analytics
for credentials. No refresh tokens. D06 Reload and new tab require login.
D07 POST /api/v1/auth/logout with the same bearer, no body or content type.
204 empty only after account-wide version increment and audit commit.
All pre-change tokens fail subsequent live checks, including in other tabs.
Replay gets 401. In-flight work may finish. Clear local state on every outcome.
If offline or uncertain, warn that global invalidation is unconfirmed.
D08 Every application reply has Cache-Control no-store and X-Request-ID.
C02 example {"error":{"code":"AUTHENTICATION_FAILED","message":"Sign-in failed.","request_id":"c3051832-6330-4809-9629-e6845a770e21"}}
C1 proposes 400 AUTHENTICATION_FAILED for all rejected login credentials
instead of the earlier 401 suggestion. Review explicitly. 400 INVALID_OPERATION
for ambiguous headers or framing. Protected 401 SESSION_INVALID with Bearer
challenge for missing or invalid session. Future 403 ACCESS_DENIED for
authorized identity lacking permission. 408/415 HTTP_ERROR, 413 PAYLOAD_TOO_LARGE,
422 VALIDATION_ERROR, 429 AUTH_RATE_LIMITED with Retry-After, 500 INTERNAL_ERROR,
503 DEPENDENCY_UNAVAILABLE. All errors static. Clear on session 401 once.
403 keeps the session. Never auto-replay mutations or show raw exceptions.
D09 Single process, global 30 per minute, peer 10 per minute and normalized
account 5 per 15 minutes as refill rates with corresponding full bursts.
All attempts count at their gate. Unknown names treated equally. Honor
Retry-After. D10 One admitted login, one off-loop 64 MiB hash, no waiting,
503 on saturation. Confirm busy, countdown and duplicate-submit UI behavior.
D11 Controlled local admin provisioning only. No default or demo credentials.
D12 No browser DB access. Runtime reads only. Account-wide logout and audit
require separate grants. D13 Verify actual browser origin. Candidate development
origin http://127.0.0.1:5173 and API http://127.0.0.1:8000/api/v1 on one host.
Allow GET and POST, OPTIONS preflight, Authorization and Content-Type, retain
existing Idempotency-Key for other commands. Expose X-Request-ID, Retry-After
and WWW-Authenticate. No wildcard or credentialed cookies.
D14 Review typed client, strict response validation, initial signed-out state,
pending login, /me loading before routing, active, expired and logout states.
Clear scoped results and ignore stale completions. On network/503 block
protected data and permit deliberate revalidation. Never infer login from
a preview. D15 Future private HTTPS FastAPI between laptops needs separately
approved origins and addresses. No direct database access. Raw data stays local.

Return one recommendation from APPROVED, APPROVED WITH CONDITIONS, CHANGES REQUIRED
or BLOCKED. Supply a row for D01–D15 with evidence and decision. For each
disagreement state the exact proposed requirement, existing frontend behavior,
compatibility problem, suggested correction, reason and affected files with
line references. Include actual origin evidence, missing sources, acceptance
cases, blockers and ownership. Distinguish technical recommendation from my
actual human sign-off. Do not authorize implementation or represent joint approval.
```
