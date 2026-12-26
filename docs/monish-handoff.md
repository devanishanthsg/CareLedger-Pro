# Monish's review handoff

The local G04 foundation awaits synchronization and shared review. No feature
branch, application code or real dataset is included. See the [module tracker](module-tracker.md).

## Review requested

- Confirm G01 and review the [G02 baseline](project-baseline.md) and proposed
  [G03 contracts](../contracts/contract-registry.md). Record disagreements before
  freezing shared interfaces.
- **M01–M06** — Select and license the diabetes dataset first. Agree on target
  mapping, feature order, units and common transformations before training.
  Heart disease and 30-day readmission follow the diabetes milestone.
- **M07–M10** — Review three authenticated clients, the same starting model,
  CLM1 full parameters, optimizer and seed handling, unique training sample
  counts and the weighted FedAvg input and output contract.
- **M11–M12** — Agree on evaluation splits, aggregate metrics, undefined values
  and the separate centralized research comparison. Keep patient-level results local.
- **M13–M15** — Review React's `/api/v1` interactions, pending and verified model
  states, receipts, inclusion proofs and the local prediction interface.

Review [C-FIX-01 through C-FIX-06](../contracts/corrections-register.md)
together. In particular, agree how clients obtain the exact preprocessing
specification, how post-freeze deactivation is handled and where inference runs.

Nishanth owns the backend, persistence, security, orchestration, blockchain and
verification. Both owners share integration tests, synthetic fixtures, contracts,
experiments and documentation. The future M01 branch is
`feature/m01-dataset-selection` from `develop` after approval.
