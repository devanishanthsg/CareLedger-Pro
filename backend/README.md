# CareLedger-Pro backend

N01 provides a loopback FastAPI process for liveness and readiness checks.
N03 adds [local MySQL persistence and migration checks](../database/docs/n03-integration.md).
Business accounts, workers, training and ledger connections remain future work.
This is an engineering research prototype with no clinical validation.

## Windows PowerShell

Tested with Windows x64, CPython 3.12.3 and the bundled pip 24.0.
The pins in [requirements.txt](requirements.txt) cover runtime dependencies.
[requirements-dev.txt](requirements-dev.txt) includes those pins and the test tools.
Other platforms and Python versions are unverified.

Start at the repository root. Check free space on the project and temporary
volumes and preserve at least 1 GB on each. Create the environment once, only
if it does not already exist.

```powershell
py -3.12 -m venv .venv
```

Use the environment interpreter directly. No activation or execution policy
change is needed. These settings apply to the current PowerShell session.

```powershell
$env:PIP_CONFIG_FILE = 'nul'
.\.venv\Scripts\python.exe -I -m pip --isolated --require-virtualenv --disable-pip-version-check --no-cache-dir --timeout 18 --retries 1 install --index-url https://pypi.org/simple --only-binary=:all: --no-compile -r backend/requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
Set-Location backend
..\.venv\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider
..\.venv\Scripts\python.exe -B -m app.main
```

The last command runs Uvicorn on `127.0.0.1:8000` by default. Stop with Ctrl+C.
Use an available local port if 8000 is occupied. The launcher disables Uvicorn
access and proxy-header processing. If invoking Uvicorn directly, use
`..\.venv\Scripts\python.exe -B -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers`.
The explicit command-line socket options control that launch.

## Configuration

Defaults work without credentials or a real environment file. Process variables
override the optional repository-root `.env` regardless of the working directory.
The shared [.env.example](../.env.example) contains provisional values for
future modules. N01 ignores those unused integration keys. Never put real secrets
in the template. For example, set `$env:BACKEND_PORT = '8100'` before launching
`python -m app.main` with the project interpreter.

| Variable | Default and rule |
|---|---|
| APP_NAME | CareLedger-Pro |
| DB_HOST and DB_PORT | Only `127.0.0.1` and `3306` |
| DB_NAME and DB_USERNAME | `careledger_pro` with `clp_runtime`. Only test mode allows `careledger_pro_test` with `clp_test`. |
| DB_PASSWORD | Unset means liveness only. Supply through protected configuration. |
| APP_ENV | development. Also accepts test and production. |
| API_VERSION | v1, from which the router builds `/api/v1` |
| BACKEND_HOST | Only `127.0.0.1` |
| BACKEND_PORT | 8000, from 1 through 65535 |
| LOG_LEVEL | INFO. Also accepts DEBUG, WARNING, ERROR and CRITICAL. |
| DEBUG | false. Enables extra console diagnostics only. HTTP tracebacks stay off. |
| DOCS_ENABLED | Enabled by default only in development. Set false to disable all three documentation routes. |
| FRONTEND_ORIGIN | Development defaults to `http://127.0.0.1:5173`. Other environments default to no allowed origins. |

Production rejects enabled docs, debug behavior, DEBUG logging and non-HTTPS
browser origins. The frontend setting accepts comma-separated canonical HTTP(S)
origins without paths, trailing slashes, wildcards or credentials. Explicitly add
`http://localhost:5173` if that is the actual origin. CORS permits GET, supports
Authorization, Content-Type and Idempotency-Key, exposes X-Request-ID and leaves
credentialed browser requests disabled. CORS provides no authentication.

## HTTP contract

| GET path | Expected HTTP status | Body |
|---|---|---|
| `/api/v1/health` | 200 | `{"status":"UP"}` |
| `/api/v1/health/ready` with compatible MySQL | 200 | `{"status":"DEGRADED","core_api":"READY","training":"TEMPORARILY_UNAVAILABLE"}` |

The readiness decision returns HTTP 503 with `NOT_READY` and `core_api=NOT_READY`
when credentials are absent, the pool is busy beyond its checkout limit, the
database is unavailable, the Alembic revision differs or a required table is
missing. Liveness stays independent. Training remains unavailable. No admin
diagnostics are exposed. Run the explicit MySQL suite separately from the
ordinary pytest command above. See the N03 guide for credential file settings.

Development URLs are [Swagger UI](http://127.0.0.1:8000/docs),
[ReDoc](http://127.0.0.1:8000/redoc) and
[OpenAPI JSON](http://127.0.0.1:8000/openapi.json).
The interactive HTML pages reference external UI assets. The JSON schema and
in-process tests require no internet connection.

Each HTTP response carries a new server-generated UUIDv4 in `X-Request-ID`.
Client-supplied IDs are ignored. An unknown route returns HTTP 404 with the
same ID in the error body. Illustrative shape:

```json
{"error":{"code":"RESOURCE_NOT_FOUND","message":"The requested resource was not found.","request_id":"<server UUIDv4>"}}
```

C02 maps 400, 404, 413, 422, 500 and 503 to reviewed public messages. Other
framework errors retain their status and use the proposed fallback `HTTP_ERROR`,
including 405 with Allow. Raw rejected values and optional validation details
are omitted. Readiness 503 uses the separate C29 capability response.

## Code and verification

- `app/main.py` exposes `create_app(settings)` and `app`. It composes the
  versioned router, handlers, error boundary, CORS and request context.
- `app/api/v1/` contains only the router and health routes. `app/schemas/`
  defines health and error responses.
- `app/core/` owns settings, diagnostic logging and errors.
  `app/middleware/` owns HTTP request IDs, timing and CORS preflight handling.
- `tests/` uses pytest, AnyIO and HTTPX's in-process ASGI transport, including
  explicit startup and shutdown. Synthetic failure routes exist only in tests.

Console diagnostics use UTC, severity, request ID, method, registered route
template, status and duration. Unknown paths use a fixed label. Bodies, raw URLs,
headers and exception text stay out of request logs. The HTTP error boundary
handles unexpected route failures before they reach Uvicorn's traceback logger.
These diagnostics provide no durable N13 audit trail.

## N04-B request admission

The only production API operations remain the two bodyless health GETs. N04-B
adds infrastructure for future approved routes and no new public contract.
The [body tests](tests/test_body_limit.py) register synthetic routes on an
isolated application. Run them from `backend` with
`..\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests/test_body_limit.py`.

For a jointly approved JSON operation, select
`APIRouter(route_class=BoundedJSONRoute)` in the declaring router and include
it before `create_app` completes. The factory checks effective body fields
(including dependencies) and methods other than GET, HEAD and OPTIONS. Its
registration check cannot detect later route additions or manual reads in
bodyless handlers. Keep those handlers and outer middleware free of body reads.

The [guard](app/middleware/body_limit.py) runs after method selection inside
the existing request context, CORS and error handlers. It rejects visible
framing conflicts and oversized declarations before receiving content. It
counts actual ASGI bytes even without Content-Length, including across empty
events. Exactly 32,768 bytes are permitted. A chunk that crosses the limit is
rejected before copying. The guard neither drains the remaining stream nor
retains a list of frames. A disconnect aborts processing. Cancellation propagates.

Only complete, length-consistent bodies reach validation. Nonempty content
requires application/json with optional UTF-8 charset and no compression.
An empty body still depends on the endpoint schema. A strict precheck rejects
malformed UTF-8, duplicate names and nonfinite numbers. It discards its decoded
result before replaying the original bytes once to FastAPI for ordinary schema
validation. The byte ceiling bounds content, not total memory. Account for
server buffers, the immutable copy and decoded objects separately.

Internal safeguards for this slice use 5 seconds idle and 10 seconds total
receive time, 32 nesting levels, 1,024 combined container starts and commas
outside strings, and 128 characters per number. Review these choices before
adopting a business contract. Existing C02 handlers map visible framing errors
to 400, overflow to 413 and invalid JSON or fields to 422. Receive timeout
(408) and unsupported media or encoding (415) use the existing HTTP_ERROR
fallback. The HTTP server controls wire framing and connection reuse. Tests
use in-process ASGI events and do not establish network behavior.

The shared byte reader also counts opaque multipart framing in tests only.
There is no upload route or multipart parser. N01-F01 remains open for actual
multipart enforcement of 8,192 metadata bytes, 16,384 artifact bytes and
32,768 total bytes, cleanup and the separate artifact validation rules.
Keep the [six shared corrections](../contracts/corrections-register.md) open.
Public authentication, object authorization, audited writes and replay remain deferred.
N02 owns the MySQL schema. N03 owns the engine and transaction boundary.

## N05-B internal authentication

The [authentication package](app/auth/) has no application startup hooks,
HTTP routes, default keys or browser contract. The health surface and GET-only
CORS policy remain unchanged. Use synthetic identities only.

- Construct `Authentication` with an `IdentityReader(database.sessions)`,
  `Passwords`, `AccessTokens` and a freshly salted dummy verifier generated
  at the configured cost from an independent random value. Keep signing
  material separate from database, ledger and test credentials.
- `sign_in` lowercases a printable ASCII login of 1–64 characters without
  spaces. It releases the read session before password work, uses a dummy
  check for missing or inactive identities, and compares fresh account,
  credential, membership and hospital state before issuing an access token.
  This reduces observable differences without guaranteeing equal timing.
- `authenticate` verifies the token and reads the current identity on every
  call. An administrator must have no membership. Both hospital account
  types require active membership at an active hospital. A principal carries
  public identifiers and a role. N06 must still authorize each action.
  Never authorize with a decoded token alone.
- Handle `AuthenticationFailed` with a generic denial and
  `AuthenticationUnavailable` by failing closed. Keep credentials, verifiers,
  tokens, raw exceptions and SQL parameters out of diagnostics.

### Private security profile

Passwords use NFC and 15–128 Unicode code points, with a 256-code-point
pre-normalization ceiling. Whitespace is preserved. Argon2id v19 uses a
random 16-byte salt, a 32-byte output and one lane. The supported range is
19,456–65,536 KiB and 2–4 iterations. The default of 64 MiB and three
iterations fit the local sequential trial at about 0.27 seconds per check.
One process-wide slot bounds native work off the asyncio loop. Overload
fails immediately and cancellation leaves the slot held until work ends.
Rehash detection is advisory. Runtime reads never upgrade stored hashes.

The private HS256 profile requires a dedicated externally generated random
32-byte key supplied as `SecretBytes`, explicit algorithm, issuer, audience
and 1–900 second lifetime. Clock tolerance defaults to zero and is capped
at 30 seconds. Configuration checks cannot establish key entropy or custody.
The verifier admits at most 4,096 ASCII bytes and one exact access type.
No token-provided key selection is supported. UTC integer issue seconds
plus a signed microsecond fraction preserve MySQL DATETIME(6) precision.
Issuance before `credential_at` fails. Equality passes only with a matching
`token_version` and valid live identity. Any future credential or disablement
workflow must atomically advance the account version to prevent old tokens
from returning to use. This reader cannot revoke a token itself.

Run the offline checks from `backend` with
`..\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests`.
Use the [N03 opt-in procedure](../database/docs/n03-integration.md) for
`mysql_tests`. The new live fixtures use the test account and roll back.
No operational account or signing material is needed.

Before enabling login, agree frontend contracts and protected transport,
review input rules and compromised-password screening, design throttling,
audit and key lifecycle, and authorize any required writes. Browser storage,
service provisioning, expiry UX, logout, refresh and recovery remain open.
