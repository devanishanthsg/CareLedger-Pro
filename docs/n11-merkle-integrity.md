# N11 · Offline training commitments and inclusion proofs

**Proposed C20, C21, C30 and C31 subset.** Independent synthetic implementation on develop `40177aa`. Joint contract approval and independent human review remain pending. No API, storage, model processing, RPC or ledger action occurs here.

## Use from the backend

- [canonical.py](../backend/app/integrity/canonical.py) provides `encode(value) -> bytes` and `decode(raw: bytes) -> dict`.
- [merkle.py](../backend/app/integrity/merkle.py) provides `build`, `validate_manifest`, `Commitment.proof`, `verify`, and generic digest helpers `parent` and `tree_levels`. Importing this package requires only Python's standard library.

```python
from app.integrity.canonical import decode
from app.integrity.merkle import build, validate_manifest, verify

# Obtain policy, entries and references separately from the trusted workflow.
policy = dict(expected_context=round_context, enrolled=hospital_ids, sample_limit=profile_limit)
candidate = build(accepted_entries, **policy)
frozen = validate_manifest(decode(frozen_bytes), **policy)
proof = frozen.proof(authorized_update_id)
verify(proof, expected_context=round_context, expected_update_id=authorized_update_id,
       receipt=accepted_entry, expected_root=trusted_root_bytes, sample_limit=profile_limit)
```

A commitment is an immutable snapshot with canonical manifest and context bytes, raw manifest digest, ordered digest levels, raw tree root and committed root. Proofs are detached dictionaries. Supply a complete five-field receipt and **independently trusted 32-byte committed root**. Successful verification returns normally with no value. Both construction and manifest validation recompute candidates. Compare with trusted references before relying on them. A finalized document with changed but syntactically valid contributions can only be checked against external acceptance evidence.

## Typed inputs and canonical bytes

| Exact object | Required fields |
|---|---|
| Entry | hospital_id, update_id, submission_id, artifact_hash, sample_count |
| Context | manifest_version = 1, session_id, round_id, round_number, base_model_hash, feature_contract_hash, training_config_hash, submission_count = 3 |
| Manifest | All context fields plus entries |
| Offline proof | proof_version = 1, update_id, context, leaf, leaf_index, siblings, tree_root, committed_root |
| Sibling | position (LEFT or RIGHT), hash |

Use plain Python dictionaries, lists, integers and strings. Enrollment accepts a list, tuple, set or frozenset of three distinct IDs. Require canonical lowercase UUIDv4, 64 lowercase hex digits per hash, round 1–100 and positive sample counts up to an explicit profile limit. The limit must fit the 10,000,000 storage ceiling in [model_updates](../backend/app/db/models.py). The fixture's synthetic limit of 100 confers no scientific approval. Enforce the session-specific round target in the supplying workflow. Exactly one update per enrolled hospital, with IDs unique within each identity field. The workflow must check each update against common metadata before freezing. Entries contain no per-update round fields.

CJ1 uses printable ASCII in UTF-8 without BOM, keys matching `[a-z][a-z0-9_]*` in ASCII order, ordered arrays and decimal integers within ±9,007,199,254,740,991. Escape quotes and backslashes, leave solidus literal. No whitespace between tokens, trailing newline, control characters, floats, booleans or null. This is the non-null training subset. The integrated baseline has no reusable Python CJ1 codec. The unmerged C22 helper depends on a different schema and the ledger decoder is unchanged.

For raw input, call decode before schema validation. Only canonical object bytes are accepted. A 4,096-byte limit, eight container levels and a 256-separator scan bound the parser. Reject duplicate decoded keys, negative zero and noncanonical spellings, then require byte equality with the validated encoding. Encoding permits at most 128 values including containers. The outer fixture file is ordinary JSON containing exact CJ1 strings. Native Python objects alone cannot preserve duplicate-key or numeric spelling evidence.

## Construction and proof rules

Sort a copy by hospital UUID ASCII bytes. Reject unsorted finalized manifests. Let H be SHA-256 and each prefix below a single byte. Use binary digest inputs and lowercase hex only for transport and display.

```text
manifest_digest = H(UTF8("CLP/MANIFEST/1") || 0x00 || CJ1(manifest))
L(entry)        = H(0x00 || CJ1(entry))
P(left,right)   = H(0x01 || left || right)
R               = H(0x02 || CJ1(context) || T)

                       R
                 context + T
                         |
                    P(P12,P33)
                    /        \
                  P12        P33
                 /   \      /   \
                LA   LB    LC   LC (structural copy)
```

The generic helper accepts 1–1,024 raw leaves as a small local memory bound. A singleton is its own root. Duplicate the last digest at every odd width above one. This never adds an accepted entry. Only three-entry manifests and proofs are supported.

Check the exact shape, versions, update, full receipt, independently expected context and count, zero-based index and exact two-level path. At every width derive the side from parity, require self-duplication for a missing partner, hash in order and halve the index and round the width up. Check both reconstructed roots and the separate trusted root. No other entry appears in the proof.

| Synthetic hospital | Count | Index | First sibling | Second sibling |
|---|---:|---:|---|---|
| A | 10 | 0 | RIGHT LB | RIGHT P33 |
| B | 20 | 1 | LEFT LA | RIGHT P33 |
| C | 30 | 2 | RIGHT LC | LEFT P12 |

| Golden value | SHA-256 hex |
|---|---|
| Manifest | `ca15197a8f5c8175cf9b9a283653a9a23cd07a567dfe8490b5d309d9dfffdb38` |
| LA | `11ae65ba97a9ea2a02428fee6b5c53fd1357f51ad83d3f5f52e497fd4254a335` |
| LB | `4272261d26b03ad78faecad2649d947191aded2bc73c8828363b393435e5f3bf` |
| LC | `202cb298fa68050fcabb4c45fea69c27e0c872aad9e1ba673af4cd759076cb7b` |
| P12 | `dd22fd523fbede482fad98aca9d64a99097b185178c41c5b3e30d33ec3481c76` |
| P33 | `c605542540d4a2e0a428197c1a26a3a8bb047b775ab9885e0d6d7213d6f77ed5` |
| T | `e6143092b50cac208c3591f5dc5639d1d90906666af0727459cc95461fa7fb11` |
| R | `4ee4f1dbec080f34c8bf1e1ae2febccbc3f28d14edfc95d4dc340e1da5ffe0ee` |

Ordering takes O(n log n). Hashing and storing levels take O(n) time and space with bounded entries. Proof generation decodes and scans the frozen manifest in O(n), then walks cached levels in O(log n). Proof size and verification hashes take O(log n) excluding bounded input checks.

## Failure and integration boundaries

- InvalidCJ1, InvalidManifest, InvalidContribution, DuplicateIdentity, InvalidTree, UnknownUpdate and InvalidProof identify input faults. Mismatch indicates a disagreement with evidence or reconstructed values. A future C21 adapter can map invalid proofs to 422 INVALID_MERKLE_PROOF. MissingReference is a dependency failure. Keep unavailable ledger evidence distinct from a failed comparison.
- N06 must authorize proof access and bind the caller to the hospital. N08 must supply frozen accepted entries, verified enrollment, profile, receipt and context. N12 must verify artifact bytes against artifact_hash.
- N10 submits the committed root R and manifest digest under the approved ledger contract. Only after independently verifying the confirmed event and its binding should the future adapter add ledger_event_id and confirmation_height to the response. Separate those fields before calling the offline verifier. No offline result receives a ledger trust label.
- N13 records integrity checks and discrepancies under a separate policy. C22 audit batches remain independent. M15 may present only authorized evidence and verification status.
- Membership against a trusted root says nothing about medical accuracy, honest training, sample truthfulness, FedAvg correctness, clinical effectiveness or actual blockchain confirmation. Hashing alone does not guarantee privacy. Proofs reveal one contribution and the common context.

## Reproduction and evidence

[The independent Go reference](../contracts/fixtures/merkle_reference.go) explicitly constructs all three paths using fixed synthetic inputs and the standard library. It generated [the golden fixture](../contracts/fixtures/merkle-v1.json) with `-create` in exclusive-create mode. Normal runs compare the complete file. [Python tests](../backend/tests/test_merkle.py) compare the canonical bytes, every digest and all paths, then verify each proof independently against the fixture. This establishes agreement for this vector only. Broader C31 interoperability remains open.

From the repository root, use the installed Python environment and Go with GOTOOLCHAIN=local, GOPROXY=off and GO111MODULE=off.

```text
go run contracts/fixtures/merkle_reference.go
python -m pytest -q backend/tests/test_merkle.py
python -m pytest -q backend/tests -m "not mysql"
```

Python 3.12.3 and Go 1.26.12 on Windows. All CRY-08 through CRY-18 passed, including all three paths and six arrival permutations. The final offline suite passed 429 distinct pytest cases comprising 250 existing regressions, 17 N11 positive cases and 162 N11 rejection cases. The 30 historical MySQL cases were excluded. Go independently regenerated and matched the fixture. No blockchain runtime or validator was used.

The final combined pytest run sampled a 164.27 MB peak Python working set over 382 observations. The lowest sampled available RAM across test runs was 6,704.48 MB. Initial free disk was 79,688.63 MB on C and 113,594.26 MB on D. Workspace allocation before switching branches was 1,173.81 MB. The six source, test and fixture files excluding this document allocated 45,128 bytes. Values use decimal MB and exclude whole-system peaks and transient compiler storage. No new dependency or expenditure.
