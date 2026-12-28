# N05-B integration and shared authentication decisions

[PR #8](https://github.com/devanishanthsg/CareLedger-Pro/pull/8) merged into
`develop` on 28 December 2026. Nishanth's owner-led technical review with
Codex assistance passed for the [internal foundation](../backend/README.md#n05-b-internal-authentication).
Independent human review is deferred. **Full N05 remains incomplete.**
No public authentication route or N06 authorization policy was added.

## Integration evidence

| Git object | Verified revision |
|---|---|
| Previous develop, including N04 | `b35113cb7b5facee787090b2602117a1b2f12ec8` |
| Reviewed feature | `e8c2164fe99678426d00978105b6c7a2b03e8dc3` |
| [Two-parent merge](https://github.com/devanishanthsg/CareLedger-Pro/commit/68642ffafc3696995b57d755a6e14c102921b626) | `68642ffafc3696995b57d755a6e14c102921b626` |
| Preview and integrated tree | `d38456f70122615ec17001420fda06d5b4785102` |

The merge preserved both parents and all ten reviewed file versions. The
read-only preview used the feature checkout because its direct parent was
the current base. No conflict, deleted file, migration or change to the
shared contracts appeared. The feature branch was retained.

| Verification | Preview | Integrated develop |
|---|---:|---:|
| Collected and passed | 280 | 280 |
| Live MySQL cases included | 30 | 30 |
| Failed, skipped, blocked or unexecuted | 0 | 0 |
| Pytest duration | 10.08 s | 9.83 s |
| Python worker peak | 166.90 MB | 167.73 MB |
| Shared MySQL peak during tests | 129.33 MB | 152.49 MB |
| Highest simultaneous Python and MySQL sample | 269.25 MB | 308.99 MB |
| Minimum available RAM during tests | 6,187.44 MB | 6,412.07 MB |

Each run covered 147 prior cases plus 28 password, 69 JWT, 33 identity and
three additional real-engine cases. Both dependency checks passed. Decimal
MB. Workspace allocation after integration was 1,105.45 MB. Including the
earlier physical allocation estimate for both project schemas gives about
1,113.84 MB against the 3,000 MB preference. The preview added no measured
disk allocation. Development cost was ₹0.

The focused security checks covered bounded Argon2id work, strict JWT
validation, disabled identities, current affiliations, microsecond rotation
boundaries, account-wide invalidation and sanitized failures. No operational
credentials or private runtime content appeared in the integration delta.
Both runs used synthetic test fixtures. MySQL 8.0.44 retained revision
`0001_n02`, schema parity and restricted grants. The application reads
identity data with SELECT only. No service or firewall settings changed.
The local policy check found no applicable inbound MySQL allowance.
Independent external reachability, 8.4 LTS, restart and recovery remain open.

## Compatibility matrix

The [G03 registry](../contracts/contract-registry.md) records responsibilities.
Nishanth's conditional approval leaves joint C03 and C28 decisions open.
The [frontend handover](https://github.com/devanishanthsg/CareLedger-Pro/blob/d24ce8422c3175d81ec211219b023b0a4dc292c3/frontend/docs/m13-handover.md)
describes a simulated workspace selection. It supplies no trusted identity.
The paths and payloads below are proposals for review.

| Area | Verified behavior | Decision still required |
|---|---|---|
| Login | No endpoint. Internal sign-in uses a normalized identifier and password. | Review `POST /api/v1/auth/login`, strict username and password strings, service flow, response token, token type and expiry fields. Never accept a client-selected role or site. |
| Current identity | The principal contains public user and optional hospital IDs and a role. | Review `GET /api/v1/auth/me`, public fields, expiry representation and access to scoped data. N06 owns permissions and ownership. |
| Status and errors | C02 has static errors and server-generated `X-Request-ID` correlation. Login errors have no HTTP mapping. | Agree success status, generic 401 and challenge, 429 cooldown, 503 outages, safe error codes and the N06 403 or concealed 404 policy. |
| JWT | Internal HS256, exact issuer and audience, UUID subject and token ID, issue seconds and microseconds, not-before, expiry and account version. The private lifetime ceiling is 900 seconds. | Agree issuer, audience, claims, lifetime, clock tolerance, expiration and reauthentication. Template values do not establish a shared profile. |
| Logout | A changed account version invalidates earlier tokens on the next live check. There is no revocation writer. | Decide if a logout route is needed, local clearing versus account-wide invalidation, audit and write permissions. Per-device invalidation needs separate design. |
| Browser | Demo selection clears on reload. No live session, refresh or persistent token. | Agree startup identity check, Authorization bearer format, memory-only handling versus reviewed alternatives, reload, expiry, sign-out and 401 cleanup. Discard late responses. Never fall back to mock data. |
| Origins and transport | GET-only CORS. Application routes remain `GET /api/v1/health` and `GET /api/v1/health/ready`. | Confirm allowed origins, preflight, POST and exposed headers. Cross-laptop access requires protected, authenticated and authorized FastAPI connectivity. Keep MySQL local. |
| Abuse controls | One off-loop hash per process, 64 MiB, three iterations, one lane. A dummy check reduces account disclosure. | Bound admission across workers, throttle sources and accounts, review timing differences across costs, overload behavior and generic denials. |
| Inputs and operations | Internal ASCII login bound 64, NFC password length 15–128, raw cap 256. No operational key, registration or bootstrap. | Confirm credential rules, password screening, controlled admin and service provisioning, secret custody and rotation, least-privilege writes and durable audit. |

Before enabling a live client, obtain joint contract approval and run
end-to-end authentication and isolation tests. Preserve the two-versus-three
hospital discrepancy and the proposed 20-round limit versus the database
range of 1–100. Keep the [six corrections](../contracts/corrections-register.md),
[remaining verifications](outstanding-verifications.md), independent review,
blockchain validation and full G05 integration open.
