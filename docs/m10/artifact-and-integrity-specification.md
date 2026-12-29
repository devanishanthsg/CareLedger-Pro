# M10 | Proposed artifact and integrity specification

## Canonical artifacts

Use the existing [serialization](../../machine_learning/models/serialization.py) unchanged. Require 1–16,384 bytes of canonical revision 1 UTF-8 JSON. Compare SHA-256 against an independently trusted digest before decoding. Resolve the trusted feature spec and carrier first. Require loads(data, expected), State.check(expected), exact configuration and dumps(state) equal to the input. Reject duplicate keys, unknown fields, incompatible classes, non-finite or malformed encodings and unsupported versions. Preserve canonical binary64 hex encoding and positive zero. Never deserialize executable objects. CLM1 conversion and digest mapping require separate approval.

## Proposed metadata bytes

Use separate schema tags for lineage, candidate, contribution and version documents. Define closed objects with exactly the fields of their agreed schema. For local v1 use UTF-8 JSON without BOM, whitespace or trailing newline. Sort object keys by ascending ASCII bytes. Use double-quoted ASCII keys and identifier strings limited to letters, digits, underscore, hyphen and period. No escape sequences. Digests are 64 lowercase hex characters. Integers are unsigned decimal with no leading zeros except the single digit zero. Reject duplicate or unknown keys, floats, nulls, booleans and alternate encodings. Arrays retain prescribed order. Represent carrier identity by the approved configuration type and exact configuration fields using model serialization hex strings for floating values. Re-encode before acceptance. Hash each complete canonical document separately with SHA-256, excluding its own digest. These are local proposals pending G03 vectors.

## Contribution evidence

A model digest identifies bytes. Two different sets of contributions can yield identical bytes. Bind each successor to a separate careledger-contributions-v1 document derived from the same freshly admitted snapshots used during candidate verification.

| Required fields | Source and validation |
| --- | --- |
| schema, lineage_id, session, scenario, round_number | Fixed schema tag and independently frozen round context |
| task, feature, revision, feature_sha256, policy_id | Common validated Operation.policy and policy fingerprint |
| parent_version, parent_sha256 | Validated head and every accepted operation |
| aggregation_policy, candidate_sha256, total | Verified candidate, recomputed payload digest and sum of accepted eligible counts |
| contributors | Ordered array of closed entries, one per accepted site in sim-a, sim-b, sim-c order |

Each local entry contains site, observations and update_sha256. The common fields plus site and the resolved full policy identify its existing M08 Operation. Recompute each digest from Accepted.payload, reconcile the count with Expected, require unique sites, match Candidate.sites and verify each weight against observations / total. Enforce the admitted quorum, total limit of 2^53 − 1 and exact roster. Require an independently verified mapping to the original evidence. Never infer local digests from the aggregate.

For backend use propose a separate careledger-contributions-v2 schema requiring attempt_id, frozen_input_digest and a durable execution_id, submission_id and hospital_uuid on every entry. No invented IDs or null placeholders in v1. Preserve the N02 pre-aggregation freeze and its UUID-ordered leaves unchanged. This post-aggregation document binds their mapping and the resulting candidate. It cannot replace the earlier frozen manifest because its output fingerprint is unknown at freeze time.

An unsigned digest cannot authenticate contributors, prove honest computation or detect an attacker replacing all files and trusted references together. Future signing, restricted disclosure, ledger anchoring and independent trusted checkpoints require joint review. Keep counts and local fingerprints restricted.

## Single-writer local publication

1. Select a fixed access-restricted root outside Git. Use separate namespaces for immutable blobs, lineage descriptors, provenance, version records, temporary staging and local heads. Construct paths only from validated, internally generated digests and bounded numeric versions. Reject raw user paths, absolute paths, traversal, alternate streams, symlinks, junctions and reparse points. Require resolved containment under the intended root and exclusive writer control.
2. Check free space including temporary copies and the 1 GB buffer. Store canonical model bytes once per digest within the authorized scope. Verify size, hash and byte equality before reuse. Refuse collisions or corrupt pre-existing content. No overwriting immutable files.
3. Stage exclusive temporary files on the same filesystem. Write, flush, fsync, close and verify each. Install immutable objects using no-overwrite semantics. Synchronize directory changes where supported. Record a separate careledger-version-v1 object with lineage_id, version, model_sha256, byte length, format revision and origin. Initialization omits successor fields. Successors also bind the parent version and hashes, producing round, candidate ID, contribution digest and request identity.
4. Recheck the parent and approved transition under the single-writer guard. Write and synchronize a temporary head referencing lineage, version and version-record digest. Replace only the local head atomically on the same volume, then verify the visible record. Preserve earlier versions. Only records reachable from the valid head are published. Directory durability depends on the platform. A rename cannot guarantee crash consistency across independent systems.
5. On restart inspect head, ancestors, immutable references and staging remnants. An exact staged retry may reuse verified bytes after authorization. Never promote an orphan merely because its number is higher. If the outcome is ambiguous block advancement and reconcile evidence before retrying.

## Retrieval and distribution

Proposed internal input includes authenticated scope, exact lineage and requested version or an explicit head selector, expected profile and intended use. Resolve head once. Return the requested and resolved version, observed head version and digest, canonical bytes, verified fingerprint, compatible spec and configuration and integrity outcome only on success. Walk the published chain to the requested version and validate ancestry through zero. Reject inaccessible, quarantined, missing or substituted versions even when two versions share bytes.

For training, require the authorized current base. Bind the selected lineage and version to an independent [M08 Operation](../../federated_learning/training_identity.py) with the exact session, scenario, task, policy, site, round, parent_version and parent_sha256. Call restore(payload, operation, trusted=trusted) with independently supplied trusted context. Release the resulting local copy only after successful restoration. Historical retrieval never silently becomes a training base. Network endpoints and authenticated REST distribution remain with the backend and G03.

## Fail-closed recovery

| Fault | Required response |
| --- | --- |
| Missing blob, altered bytes or wrong fingerprint | Block affected retrieval and dependent use. Preserve evidence and require authorized exact-byte repair and full recheck |
| Malformed manifest, missing ancestor or invalid parent | Block the lineage. Never infer history from filenames or reset to zero |
| Unauthorized advancement, stale head or competing successor | Refuse the write and reconcile the authoritative parent. Keep the last valid publication |
| Duplicate request | Return only the previously confirmed matching outcome. Reject any identity conflict |
| Interrupted staging or insufficient space | Leave the previous head visible. Isolate unfinished files and report capacity or recovery needs |
| Interrupted head replacement | Verify whether old or new head committed. If neither is provably consistent, block reads and writes pending recovery |
| Incompatible restoration or distribution scope | Release no model. Require corrected trusted expectations and independent re-verification |

Never automatically delete history, staging evidence or orphaned artifacts. Keep recovery decisions audited. A coherent stale local history requires an external trusted checkpoint for rollback detection.
