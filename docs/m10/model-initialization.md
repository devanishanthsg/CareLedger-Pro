# M10 Task 02 | In-memory version zero

[model_artifacts.py](../../federated_learning/model_artifacts.py) implements the local foundation. No file store, registry authority, lifecycle transition or model distribution is involved.

## Lineage contract

Lineage(session, scenario, feature) is frozen. Sessions use M08's 1–64 character rule, a lowercase ASCII letter followed by lowercase letters, digits or hyphens. Scenario must be iid-proxy or quantity-skew. The feature must resolve via Policy.reference in the [five-profile matrix](model-lifecycle-specification.md). These exact identifiers are bounded by their closed lists. Neither callers nor serialized descriptors supply authoritative configuration choices.

Lineage.canonical() encodes a closed object as ASCII JSON with sorted keys, compact separators and no trailing newline. Lineage.decode(data) accepts exact bytes up to 4,096 bytes. It reconstructs from the three selectors and requires exact agreement with the entire canonical document. This rejects duplicate keys, omissions, extra fields, type aliases, malformed encodings and inconsistent claims.

| Field | Source |
| --- | --- |
| schema | careledger-lineage-v1 |
| session, scenario | Validated selectors |
| task, feature, revision, feature_sha256 | Registered specification and ordered feature identity |
| policy_id | Fingerprint of the complete M08 v1 execution policy |
| carrier | name of the approved config type and settings object containing integer seed and epochs plus big-endian binary64 lowercase hex eta0, alpha and threshold |
| serialization_revision | Integer 1 from model identity |
| aggregation_policy | m09-full-sample-v1 |

The lineage_id is SHA-256 over those bytes including the schema tag. The artifact fingerprint is SHA-256 over canonical model bytes only. InitialRecord.version_id is the pair (lineage_id, 0). Session or scenario changes can produce different version identities for identical content. A later version may legitimately reuse the same content. Session uniqueness across a registry remains future work.

## Artifact and record boundaries

Artifact(feature, carrier_bytes, serialization_revision, payload, fingerprint) stores immutable strings, bytes and an integer. carrier_bytes is the canonical encoding of the carrier subobject. Construction and state() verify exact byte type, the 1–16,384 byte limit, content digest, approved feature and carrier, canonical loads/dumps round trip, State.check and serialization.fingerprint. The existing decoder checks binary logistic revision 1, class order [0,1], finite float64 arrays and exact coefficient and bias dimensions. Each state() reconstructs a fresh State. State.extract gives independent arrays.

initial_record(lineage) delegates to M08 initialize(policy), checks zero parameters and shape, and constructs an InitialRecord with descriptor, lineage_id, artifact, version 0, origin m08-zero-v1 and absent parent_version, parent_sha256 and producing_round. Its fingerprint property reads the artifact digest. The origin label and descriptor size cap clarify the [planning specification](artifact-and-integrity-specification.md) for this local implementation. Numerical zeros have canonical positive-zero encoding under the existing serializer.

Artifact validation alone permits compatible nonzero states. verify_initial(record, expected=...) rebuilds the canonical zero record from an independent expected Lineage and its registered policy. It rechecks supplied bytes and requires full record equality, returning only the fresh reconstruction. Invalid records raise ValueError without parameter disclosure. Identical inputs are deterministic in memory. Persistent idempotency is unimplemented.

## Restoration and trust

restore_initial(record, operation, expected=..., trusted=...) verifies the record and reconciles both operations with the expected session, scenario, policy, parent version zero and exact content digest. M08 restore(payload, operation, trusted=trusted) additionally requires complete Operation equality including site and round. Supply independent authority, never derive trust from an incoming object. M08 round and parent version are independent uint32 values. The synthetic test uses round 7 with parent 0 solely to check that distinction. Restoration grants no training permission.

For Task 03, start from a freshly verified expected parent and pass independent round evidence to the existing M09 verifier. A model digest cannot attest to a contribution history. No candidate acceptance, provenance publication or successor creation exists here.

SHA-256 provides integrity relative to a trusted expectation. It provides neither a signature nor hospital authentication. Frozen objects assume trusted local code. Version zero carries no ledger, clinical, evaluation or prediction approval.

## Integration still pending

Preserve the [N02/N03 and G03 differences](architecture.md). M09 allows approved pairs while T08 expects three hospitals. Local simulation order differs from UUID order. N02 binds round number to successor version and uses unsigned SMALLINT versions. Local JSON has no approved CLM1 conversion. The database per-update ceiling of 10,000,000 and M09 total ceiling of 2^53 − 1 apply at distinct boundaries. No shared contract was changed.
