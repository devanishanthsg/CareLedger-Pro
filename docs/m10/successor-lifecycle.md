# M10 Task 03 | Successor lifecycle

Lifecycle(initial, *, expected) starts one authorized lineage using the fresh record
returned by verify_initial. The head and records properties expose detached snapshots.
There is no caller-supplied replacement head. Use one instance per lineage in a trusted
process. Python private fields and frozen records are API boundaries, not a sandbox.

## Transition

Call accept(request_id, candidate, trusted, original, *, manifest=None). Use an opaque
local request key of 1–64 ASCII letters, digits, underscores, periods or hyphens without
sensitive information. Each call requires independently authorized expectations and
[original evidence](contribution-provenance.md). A supplied manifest must exactly match
the fresh one. Only the regenerated manifest enters history.

Preparation runs outside the lock against the fixed lineage. Inside the lock, check
the request ledger and resolve the authoritative parent. New requests must match both
current version and content hash. Advance exactly once by one, rejecting overflow at
uint32 maximum. Round zero is legal for the first transition. Subsequent rounds must
increase strictly, with gaps allowed. Round 7 can produce version 1 and round 90000
version 2. The candidate must match the expected round independently.

Reuse the parent Artifact carrier and revision with the verified payload and fingerprint.
Artifact construction checks the full canonical round trip. All five profiles retain
binary logistic float64, class order [0, 1], intercept (1,), revision 1 and 16 KiB limit.

## Successor identity

Successor carries lineage and lineage_id, version, parent_version, parent_sha256,
parent_record_id, producing_round, artifact, manifest, aggregation_policy, request_id,
transition_id and record_id. Read fingerprint from the artifact, provenance digest
from manifest.digest and version_id as the lineage ID and version pair.

Use SHA-256 of compact sorted JSON with separate schema tags.

- Zero uses careledger-version-v1 with lineage_id, version, origin and content fingerprint.
- careledger-candidate-v1 binds lineage_id, parent_version, parent_sha256, parent_record_id,
  round_number, candidate_sha256, manifest_sha256 and aggregation_policy.
- Successor careledger-version-v1 binds lineage_id, version, transition_id and request_id.

Equal numerical content can recur. Different local updates can even yield the same mean.
Neither condition collapses distinct provenance or versions. verify_successor(record,
candidate, trusted, original) requires confirmed membership and a type-strict match
against reconstruction from the actual historical parent and fresh evidence.

## Failure and retry scope

Same-key retries rebuild against the original parent, returning the original record only
on exact agreement, even after subsequent advances. Changed authority, provenance, round
or result conflicts. A different key targeting an old parent is stale. The immutable
history tuple doubles as a linear request ledger. Construct the return copy before
publishing the replacement tuple under one lock. Readers share that lock. Rejection
leaves no request reservation, partial version or head change. History grows with
accepted versions and is lost on restart. No cross-instance or distributed guarantee.

## Deferred handoff

Task 04 should stage canonical bytes with metadata and evidence references, verify
the chain before recovery, compare and advance the expected head atomically, retain
request outcomes and gate retrieval and distribution. Missing history must block
recovery. A stored digest cannot substitute for originals during replay. Keep all
[Task 01 compatibility issues](model-lifecycle-specification.md) open pending G03,
including N02 participation, round equality, 65535 ceiling and serialization mapping.
Authoritative backend transactions, access control and blockchain confirmation remain
future responsibilities.
