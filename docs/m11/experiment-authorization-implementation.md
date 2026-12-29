# M11 Task 02 | Synthetic authorization and accounting

Only the one-time numerical engineering fixture is approved. No human approval is
inferred from a SHA-256 value. The trusted integration entry point checks the plan
against the separately pinned Task 02 approval and exclusively creates a spent
marker before issuance. It refuses existing results or a prior marker. The marker
contains only the public plan digest and stays in ignored local storage. A crash,
cancellation or failed run still consumes the authorization. Never remove the
marker to retry. The published evidence also blocks execution in a fresh checkout.

## Plan and issuer

[Plan](../../federated_learning/experiment_authorization.py) accepts only the fixed
synthetic identity, heart-minimal-v1 and integer 42. Compact sorted JSON binds
careledger-m11-plan-v1 to the Task 01 protocol tree, policy and feature hashes,
paired-grid-v1 partition definition, all three arms, ordered sites and scenario
counts, operation schedule, caps, evidence policy and resource ceilings. The
plan fingerprint excludes itself. The synthetic issuer checks schedule totals.
It returns an in-process capability tied to this digest and a monotonic deadline.
A Boolean, altered plan, expired capability or genuine population cannot authorize
an operation. No genuine permit is issued or accepted.

## Ledger semantics

[Ledger](../../federated_learning/experiment_budget.py) serializes handles through
one process lock. The plan defines the exact ordered 60-step schedule. A durable
prefix length identifies every arm, scenario, site, seed, pass, action and cost.
Epoch 1 identifies the single-pass policy. Non-fit actions charge no training visits.
Each slot is attempt one only. Earlier slots are complete. The last is reserved,
completed or failed. Remaining counts are regenerated from the prefix and compared
to canonical checksummed bytes on reopen. Creation requires an empty protected root.

Reserve before data generation, training, evaluation or publication. Each operation
claims its ticket once. A publication reserves one aggregate, three nested checks
and a successor together. Stage, synchronize, replace and read back before entry.
An interrupted final write can leave a reserved prefix. Treat it as charged and
unresolved. Failed and reserved prefixes block all continuation. Reopen for inspection,
reconcile with committed registry state under review and seek new approval before
further work. Never infer permission from an unconfirmed head or restart at zero.

Temporary synthetic ledgers and registries are scoped to the run. The spent marker
survives cleanup. Tests use independent temporary roots, simulated reservations and
no integration entry point. Assumptions include trusted source, issuer, process and
protected local directory. Private helpers are not a sandbox. No hostile file
replacement, cross-machine replay, clock manipulation or power-loss guarantees.
Local checksums do not authenticate operators.

## Future genuine pilot gate

Require separate written approval of exact source, M02 partition and M03 feature
digests, authenticated operators, sessions, permitted populations, site mappings,
budgets, expiry, validation, cancellation and retention before implementing a
genuine issuer. M08 still accepts only its original spent genuine smoke policy.
Never use that receipt, the synthetic grant or its Boolean mode for genuine work.
A future reviewed adapter must verify authority again at optimizer entry, with a
durable restricted ledger and independent recovery procedures. Preserve M02
VerifiedPartitions stream completion and context exit, M07 whole groups and scoped
clients. Consider reusing only authenticated immutable contexts with fresh handles,
digest invalidation, isolation, strict lifetimes and verified cleanup. No private
input or healthcare evaluation is part of this task.
