# M12 evaluation architecture v1

## Trust and plan binding

The top-level model_evaluation package reuses machine_learning and federated_learning without expanding the M11 fingerprint roots. The [protocol](evaluation-protocol.md), [matrix](evaluation-matrix.md), [exposure audit](historical-exposure-review.md), M02 and M03 manifests, historical code digest, evaluation modules and restricted M11 inventory are bound by deterministic sorted compact JSON and SHA-256. Plan bytes are private. A proposal has no execution authority.

The trusted Windows operator launches one disease batch with its confirmed plan digest. The child must be in a job with the correct marker. It rechecks plan bytes, NTFS controls and a separately provisioned canonical m12-grant-v1 decision from Monish with matching batch and plan, explicit approve-reserved-once decision and integer UTC epoch expiry within 1,800 seconds. There is no approval writer. The boundary assumes a trusted local account, filesystem and interpreter. It cannot resist a malicious operator rewriting code or deleting journals.

## Lifecycle and failure semantics

An exclusive batch directory consumes the grant before source access. Never remove it to retry. An empty or torn directory is uncertain and blocked. The append-only journal flushes and synchronizes consumption, preparation, reservations, completions and failures. A final reserved record without completion means uncertain, charged in full. A caught exception terminates the batch. Remaining numerical capacity is diagnostic only. No automatic restart. Incomplete preparation may leave only the preparation marker, so treat all its source allowances as spent.

Only the active book can prepare. The observer rejects unexpected events and overruns, then checks exact totals. One authenticated M02 session validates all study assignments. One testing stream projects only the selected M03 inputs, enforces shape, class inventory and finite float32 features, then closes. No training API receives the arrays. The existing M02 operator APIs remain unchanged. The M12 gate governs this runner, not arbitrary Python programs.

Rows stay in process memory during the batch. Each ordered role maps to its plan entry and canonical digest. The strict M11 JSON loader checks finite values, schema, class order, configuration and canonical round trip. Role, scenario and version come from the bound inventory because standalone bytes do not encode all lineage metadata. Reserve before one stable logistic probability call. Column one supplies all metrics at threshold 0.5. Drop probabilities after each call and clear temporary arrays on exit.

## Restricted output and control limits

m12-aggregate-v1 carries disease, arm, scenario, scope, seed, version, internal population, sample count, plan provenance, ordinal, definition, units, availability and limitations. Metrics use fractions, confusion and predicted totals use counts. Undefined values retain reasons. G05 and M15 require a separate disclosure review and projection before receiving any actual results. No live integration is enabled.

The existing independent Windows supervisor polls aggregate working sets and elapsed time, terminates at 1 GiB or 1,800 seconds and limits numerical threads to one. Sampling can miss transient spikes. The runner also checks process peak, expiry, free space and combined baseline plus the 1 MiB allocation against 3 GB. Only bounded journal writes are needed, below 10 MB temporary and 4 GB hard limits. No external concurrent growth is assumed. Retain supervisor timing and exit status separately during future authorized execution.
