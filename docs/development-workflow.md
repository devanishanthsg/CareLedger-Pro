# Development workflow

| Branch | Purpose |
|---|---|
| `main` | Stable, reviewed project history |
| `develop` | Shared integration branch for reviewed prerequisites |
| `feature/n01-backend-foundation` | N01 backend foundation, merged |
| `feature/n02-database-design` | N02 physical design, merged |
| `feature/n03-database-integration` | N03 MySQL integration, merged in PR #6 |
| `feature/n04-rest-api-foundation` | N04 independent REST foundation, merged in PR #7 |
| `feature/n05-authentication-foundation` | [N05-B internal authentication](n05-b-integration.md), merged in PR #8 |
| `feature/n09a-blockchain-feasibility` | Single-validator prototype, separate from develop |
| `feature/m01-dataset-selection` | Future Monish branch for M01 |

## G05-R3 prerequisite review

**N03 was ready for separate authorization.** Nishanth led the technical
self-review with Codex assistance. Both prerequisite reviews passed. Monish's
independent review is deferred. Full G05 integration remains open.

| Evidence | Outcome |
|---|---|
| [N01 PR #1](https://github.com/devanishanthsg/CareLedger-Pro/pull/1) | Merged at `26a462d`. All 46 tests passed on the original head and again after integration. |
| [N02 PR #2](https://github.com/devanishanthsg/CareLedger-Pro/pull/2) | Correction `e203557` closed G05-F01 at design level. Merge `3dba994` resolved the adjacent tracker rows. PR merged at `3e60186`. |
| Integrated verification | Dependency checks and all 46 backend tests passed with zero failures or skips. The 23 tables, 234 columns, 32 references, 77 indexes and 53 checks matched the supporting documents. |
| [N09-A PR #3](https://github.com/devanishanthsg/CareLedger-Pro/pull/3) | Published separately at `ba2a992`. No node or blockchain transaction was needed for this review. |

The original session check allowed 101 rounds. The [corrected schema](../database/schema.sql)
requires three participants and a non-null target of 1 through 100. Static
comparison with N09-A matched all nine added cases in the [69-case plan](../database/tests/acceptance-cases.md).
At that stage, MySQL enforcement, service validation and migration parity
still required runtime tests. See the [module tracker](module-tracker.md)
for subsequent integration evidence.

Keep the [outstanding verifications](outstanding-verifications.md) and all
seven N01 follow-ups open, including body limits, dependency assessment,
frontend origin, scientific stack compatibility, offline Swagger assets,
shared README review and independent review. The [six G03 corrections](../contracts/corrections-register.md)
remain open. C-FIX-02 and C-FIX-05 have prototype evidence for CJ1 and trusted
local RPC. C-FIX-03 has a durable receipt design. Feature distribution,
post-freeze deactivation recovery and hospital-local inference still require
joint decisions. No scientific or shared architecture approval is implied.

Retain N09A-F03 through F08 for replay scalability, crash and power-loss
recovery, four-validator quorum and hash agreement, independent proof limits,
peak storage measurement and security assessment.

## Working on a module

1. Check the [module tracker](module-tracker.md) and relevant shared contracts.
2. After authorization, branch from the agreed integration revision. Introduce
   component directories as their implementation starts.
3. Keep changes scoped to the module. Review shared interface changes together
   using the [contract change process](../contracts/README.md).
4. Check the working tree and inspect the staged diff before committing. Review
   work for integration into `develop` before promoting stable work to `main`.

## Public repository hygiene

- Use [.env.example](../.env.example) only as a template. Keep real local
  configuration, passwords, signing keys and validator state out of version control.
- Keep datasets outside the repository or in ignored dataset locations. Only
  publish reviewed acquisition code, documentation and permitted manifests.
- Put generated model artifacts, updates and node state under ignored runtime
  paths. Keep database exports in `database/dumps/`. Keep SQL migrations in source.
- Review all fixtures. Only small, approved synthetic inputs belong in
  `contracts/fixtures/`. Place byte-exact vectors in a `bytes/` subdirectory there
  to prevent text normalization, even when a vector looks like JSON.
- Ordinary text uses LF. Windows command and PowerShell scripts use CRLF on checkout.
- Ignore rules do not protect already tracked files. Check exact paths with
  `git check-ignore -v --no-index` and inspect staged contents before sharing.
