# Development workflow

| Branch | Purpose |
|---|---|
| `main` | Stable, reviewed project history |
| `develop` | Shared integration branch, prepared locally during G04 |
| `feature/n01-backend-foundation` | Future Nishanth branch for N01 |
| `feature/m01-dataset-selection` | Future Monish branch for M01 |

The feature branch names are reserved for future work. Remote synchronization
of the local foundation awaits separate authorization.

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
