# M10 Task 04 | Local model registry

## Scope and API

Use Registry(root, expected) from federated_learning.model_registry with an independently
authorized Lineage and a dedicated absolute local directory outside Git. The caller
creates and protects the directory. Reserve one root per lineage. Opening a handle
validates the path and descriptor. Call recover() to verify an existing store.
Only initialize(initial) can create zero, and only in an empty directory. It calls
verify_initial even on a retry. A nonempty store must recover successfully and returns
its original zero without changing HEAD. Never use initialization as a recovery tool.
Loss of the entire directory requires external inventory to detect.

publish(request_id, candidate, trusted, original, *, manifest=None) loads the committed
chain and seeds a private working Lifecycle. The private _from_verified_history bridge
avoids replaying local updates or assigning a public head. Only the registry uses it,
after rebuilding every link. Lifecycle.accept handles fresh admission, snapshot
verification, candidate recomputation, manifest construction and optional exact comparison.
A retry still needs the original authorized evidence. The same request and transition
return the historical outcome even after later advances. Reused keys with altered
provenance and new keys against stale parents fail. Model equality alone never decides
idempotency. Only the working copy advances before commit. No handle caches that copy.

## Disk format

All immutable filenames append 64 lowercase hexadecimal SHA-256 characters of the exact
file bytes to a fixed prefix. Each file is bounded to 1–16384 bytes. Metadata uses
compact sorted ASCII JSON with exact regeneration, rejecting duplicate keys, aliases,
unknown fields and alternate encodings.

| Name | Contents |
| --- | --- |
| line-… | Existing careledger-lineage-v1 canonical descriptor with full carrier and execution identity |
| model-… | Revision 1 canonical binary logistic JSON. Artifact checks policy, finite float64, dimensions, class order, fingerprint and re-encoding |
| manifest-… | [careledger-contributions-v1](contribution-provenance.md), including expected roster, quorum, eligible counts and local update digests |
| version-… | careledger-local-version-v1 immutable envelope, independently addressed even if model bytes recur |
| HEAD | careledger-local-head-v1 pointer to the last committed envelope |
| stage-… | Uncommitted same-directory temporary file, never a recovery source |

All version envelopes contain schema, lineage_id, uint32 version and artifact digest.
Zero adds origin. Successors add previous (parent envelope digest), parent_version,
parent_sha256, parent_record_id, round_number, manifest, request_id, transition_id,
record_id and aggregation_policy. The existing [Task 03 identities](successor-lifecycle.md)
remain distinct from envelope hashes. HEAD contains schema, lineage_id, version, tip
(envelope digest) and checksum over the other four fields. Digest inputs exclude
their own digest. No individual update bytes, credentials or training records are needed.

## Publication protocol

1. Serialize all handles through one process-wide lock. Validate the current chain
   and prepare a verified successor privately. Check free space before writes, keeping
   a 1 GiB buffer plus 1 MiB initial allowance and per-stage headroom.
2. Write each missing immutable object in the same directory, flush, fsync and read
   back exactly. Install without replacement via Windows rename or POSIX hard link
   followed by unlink of the temporary name. Existing bytes must match exactly.
3. Stage HEAD. Walk the proposed chain from the staged pointer and reconcile against
   the expected record. Compare the old committed pointer again.
4. Successful os.replace of HEAD is the sole local commit point. Read back the new
   HEAD and verify the entire chain before returning. See [recovery](distribution-and-recovery.md).

Only trusted local code may supply objects and the root. Reject relative roots,
parent traversal, symlinks, junctions, reparse points, nonregular files and multiple
links on accessed objects. Paths below the root come only from fixed names, validated
digests or tempfile. Directory permissions must exclude hostile writers. Path checks
cannot close malicious check/use races. Use one process and a local filesystem with
same-volume atomic replacement. Windows sharing locks can prevent replacement.
File fsync does not guarantee directory entry durability or unconditional power-loss
survival. No distributed lock, independent process coordination or database guarantees.
