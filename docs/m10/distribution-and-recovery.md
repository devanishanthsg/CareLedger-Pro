# M10 Task 04 | Distribution and recovery

## Reopening and reconciliation

Open Registry(root, expected) with independent authority. recover() returns a fresh
tuple from zero through the committed head. The reader checks the canonical lineage,
follows only HEAD and its digest-linked ancestors, enforces contiguous uint32 versions,
then reconstructs forward from independently initialized zero. Each successor requires
strictly increasing rounds, matching parent bytes and record identities, canonical
carrier-compatible model bytes, unique request IDs and exact transition and version
identities. The manifest must match the lineage, policy, parent and result, ordered
rosters, participation rules, bounded counts and total. Every referenced file is read
and checked on each operation. This favors a small prototype over long-chain throughput.

Stored contribution digests establish internal consistency under trusted custody.
They are not signatures. Recovery has no individual updates and cannot repeat numerical
aggregation or prove honest training. A new publish call always invokes fresh Task 03
checks, including on retries. Complete rollback or coherent replacement requires an
independent trusted checkpoint for detection. Protect the root and backups accordingly.

| Observation | Action |
| --- | --- |
| Rejection before the swap | Existing HEAD is unchanged. Investigate the fixed ValueError diagnostic and retain evidence |
| Unconfirmed during replacement or readback | Reopen and recover. Compare the original request and transition. Retry only with the identical key and authorized evidence. Never allocate a new key to resolve ambiguity |
| Staging files or unreachable envelopes | Ignore for acceptance. No promotion or automatic historical deletion |
| Interrupted first creation with no HEAD | Quarantine for investigation. Initialization refuses a nonempty root without a valid chain |
| Missing or corrupt committed data | Stop. Preserve evidence and reconcile with trusted external records. Never infer a head from filenames, roll back or fill gaps |

## Local retrieval and distribution

get(*, lineage_id, feature, version=None) verifies both selectors and returns a detached
record. Omit version for the current head or provide an authorized exact integer version.
Historical retrieval grants no training authority. No caller supplies a model path.

distribute(operation, *, trusted) revalidates both M08 operations, including the site,
against independent authority and the latest committed lineage, session, scenario,
reference policy, parent version and model fingerprint. A successor requires a later
operation round. The M08 restore boundary decodes the verified bytes and constructs
independent state per call. All five Task 02 profiles retain their existing shapes.
Distribution ends at local restoration. No optimizer, endpoint or network transport runs.

## Future integration

Keep the [G03 corrections](../../contracts/corrections-register.md) open. Coordinate
with N02/N03 on authoritative MySQL transactions, parent compare-and-advance,
unique version and request constraints, durable attempt and contributor identities,
three-hospital freeze, version/round mapping and CLM1 interoperability. Preserve
[T12 intent and T15 verification](../../database/docs/transactions.md) and ledger
confirmation gates. A local commit grants no blockchain confirmation, backend
availability, clinical approval or authorization to begin experimentation.
