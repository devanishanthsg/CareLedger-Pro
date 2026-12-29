"""C20/C21 acceptance against the independently encoded synthetic Go vector."""

from copy import deepcopy
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path

import pytest

from app.integrity import canonical as cj
from app.integrity import merkle as m

FIXTURE = Path(__file__).resolve().parents[2] / "contracts/fixtures/merkle-v1.json"
GOLD = json.loads(FIXTURE.read_bytes())
CTX = json.loads(GOLD["context_cj1"])
ENTRIES = [json.loads(raw) for raw in GOLD["entry_cj1"]]
POLICY = dict(expected_context=CTX, enrolled=GOLD["enrolled"], sample_limit=GOLD["sample_limit"])
ROOT = bytes.fromhex(GOLD["committed_root"])
OTHER_ID = "abcdefab-0000-4000-8000-00000000000a"
OTHER_HASH = "f" * 64
CONTEXT_CHANGES = [
    ("session_id", OTHER_ID), ("round_id", OTHER_ID), ("round_number", 100),
    ("base_model_hash", OTHER_HASH), ("feature_contract_hash", OTHER_HASH),
    ("training_config_hash", OTHER_HASH),
]


def reference(index=0):
    entry = ENTRIES[index]
    return dict(expected_context=CTX, expected_update_id=entry["update_id"], receipt=entry,
                expected_root=ROOT, sample_limit=POLICY["sample_limit"])


def manifest():
    return json.loads(GOLD["manifest_cj1"])


def proof(index=0):
    return deepcopy(GOLD["proofs"][index])


class TestValid:
    def test_cry08_encoding_and_leaves(self):
        assert GOLD["synthetic"] is True
        assert [e["sample_count"] for e in ENTRIES] == [10, 20, 30]
        result = m.validate_manifest(cj.decode(GOLD["manifest_cj1"].encode()), **POLICY)
        assert result.manifest_bytes == GOLD["manifest_cj1"].encode()
        assert result.context_bytes == GOLD["context_cj1"].encode()
        assert result.manifest_digest.hex() == GOLD["manifest_digest"]
        assert [cj.encode(e).decode() for e in ENTRIES] == GOLD["entry_cj1"]
        assert [node.hex() for node in result.levels[0]] == GOLD["leaves"]

    def test_cry09_single(self):
        a = bytes.fromhex(GOLD["leaves"][0])
        assert m.tree_levels([a]) == ((a,),)

    def test_cry10_ordered_pair(self):
        a, b = map(bytes.fromhex, GOLD["leaves"][:2])
        assert m.tree_levels([a, b])[-1][0].hex() == GOLD["p12"]
        assert m.parent(a, b) != m.parent(b, a)

    def test_cry11_three(self):
        result = m.build(ENTRIES, **POLICY)
        assert [len(level) for level in result.levels] == [3, 2, 1]
        assert [x.hex() for x in result.levels[1]] == [GOLD["p12"], GOLD["p33"]]
        assert result.tree_root.hex() == GOLD["tree_root"]

    def test_cry12_context_bound(self):
        result = m.build(ENTRIES, **POLICY)
        assert result.committed_root == ROOT
        assert len({ROOT, result.manifest_digest, result.tree_root}) == 3

    @pytest.mark.parametrize("index", range(3))
    def test_cry13_paths(self, index):
        result = m.build(ENTRIES, **POLICY)
        got = result.proof(ENTRIES[index]["update_id"])
        assert got == proof(index)
        m.verify(cj.decode(cj.encode(got)), **reference(index))
        got["leaf"].clear()
        got["context"].clear()
        assert result.proof(ENTRIES[index]["update_id"]) == proof(index)

    @pytest.mark.parametrize("order", list(permutations(range(3))))
    def test_order_and_immutability(self, order):
        entries = [deepcopy(ENTRIES[i]) for i in order]
        before = deepcopy(entries)
        a = m.build(entries, **POLICY)
        assert a == m.build(entries, **POLICY) == m.validate_manifest(manifest(), **POLICY)
        assert a.committed_root == ROOT
        assert entries == before
        entries[0].clear()
        assert a.proof(ENTRIES[0]["update_id"]) == proof()

    def test_odd_at_two_levels(self):
        levels = m.tree_levels([bytes([i]) * 32 for i in range(5)])
        assert [len(x) for x in levels] == [5, 3, 2, 1]
        for i in (0, 1):
            node = levels[i][-1]
            assert levels[i + 1][-1] == sha256(b"\x01" + node + node).digest()

    def test_cj1_spelling(self):
        obj = {"z": [cj.MAX_SAFE, 0, -cj.MAX_SAFE], "a": '"\\/<>&'}
        raw = b'{"a":"\\"\\\\/<>&","z":[9007199254740991,0,-9007199254740991]}'
        assert cj.encode(obj) == raw
        assert cj.decode(raw) == obj

    def test_storage_boundary(self):
        entries = deepcopy(ENTRIES)
        entries[0]["sample_count"] = m.STORAGE_LIMIT
        assert m.build(entries, **{**POLICY, "sample_limit": m.STORAGE_LIMIT}).committed_root != ROOT


class TestReject:
    @pytest.mark.parametrize("raw", [
        b'{"a":1,"a":2}', b'{"a":{"x":1,"\\u0078":1}}', b'{"a":-0}',
        b'{"a":01}', b'{"a":1.0}', b'{"a":1e2}', b'{"a":NaN}', b'{"a":null}',
        b'{"a":true}', b'{"A":0}', b'{"x-y":0}', b'{"a":"\\n"}', b'{"a":"\x7f"}',
        b'{"a":"\\ud800"}', b'{"a":"\\u0061"}', b'{"a":"\\/"}', b'{"a":"\xff"}',
        b'\xef\xbb\xbf{}', b'{"a": 0}', b'{"b":1,"a":0}', b'{}\n', b'{}{}',
        b'{"n":9007199254740992}', b'{"n":-9007199254740992}', b'[]',
        b'{"a":' + b'[' * 9 + b']' * 9 + b'}', b'{"a":[' + b'0,' * 260 + b'1]}',
        b'{"a":"' + b'x' * 4096 + b'"}',
    ])
    def test_lexical_rejection(self, raw):
        with pytest.raises(cj.InvalidCJ1):
            cj.decode(raw)

    @pytest.mark.parametrize("value", [True, False, None, 0.0, "é", 2**53, {"_": 1},
                                        [0] * 128, "x" * 4096, {1: 2}, "a\tb"])
    def test_cj1_types(self, value):
        with pytest.raises(cj.InvalidCJ1):
            cj.encode(value)

    def test_cycle(self):
        value = []
        value.append(value)
        with pytest.raises(cj.InvalidCJ1):
            cj.encode(value)

    @pytest.mark.parametrize("nodes", [[], [bytes(31)], [bytes(33)], ["0" * 64],
                                       [bytearray(32)], [bytes(32)] * 1025])
    def test_tree_inputs(self, nodes):
        with pytest.raises(m.InvalidTree):
            m.tree_levels(nodes)

    @pytest.mark.parametrize("left,right", [(b"", bytes(32)), (bytes(32), "0" * 64)])
    def test_parent_inputs(self, left, right):
        with pytest.raises(m.InvalidTree):
            m.parent(left, right)

    @pytest.mark.parametrize("key", ["hospital_id", "update_id", "submission_id"])
    def test_duplicate(self, key):
        entries = deepcopy(ENTRIES)
        entries[1][key] = entries[0][key]
        with pytest.raises(m.DuplicateIdentity):
            m.build(entries, **POLICY)

    @pytest.mark.parametrize("count", [0, 1, 2, 4, 1025])
    def test_manifest_size(self, count):
        with pytest.raises(m.InvalidManifest):
            m.build((ENTRIES * 342)[:count], **POLICY)

    @pytest.mark.parametrize("enrolled", [[], GOLD["enrolled"][:2], [OTHER_ID] * 3,
                                          [OTHER_ID, *GOLD["enrolled"][1:]]])
    def test_wrong_enrollment(self, enrolled):
        with pytest.raises(m.InvalidManifest):
            m.validate_manifest(manifest(), **{**POLICY, "enrolled": enrolled})

    def test_finalized_order(self):
        value = manifest()
        value["entries"].reverse()
        with pytest.raises(m.InvalidManifest):
            m.validate_manifest(value, **POLICY)

    @pytest.mark.parametrize("key,value", CONTEXT_CHANGES + [
        ("manifest_version", 2), ("manifest_version", True), ("round_number", 0),
        ("round_number", 101), ("round_number", True), ("submission_count", 2),
        ("submission_count", 3.0), ("submission_count", "3"),
    ])
    def test_final_context(self, key, value):
        with pytest.raises(m.InvalidManifest):
            m.validate_manifest({**manifest(), key: value}, **POLICY)

    @pytest.mark.parametrize("key,value", [
        ("hospital_id", "bad"), ("update_id", OTHER_ID.upper()),
        ("submission_id", OTHER_ID.replace("-4000", "-1000")),
        ("hospital_id", OTHER_ID.replace("-8000", "-c000")),
        ("update_id", OTHER_ID.replace("-", "")), ("artifact_hash", "g" * 64),
        ("artifact_hash", "a" * 63), ("artifact_hash", "F" * 64),
        ("sample_count", True), ("sample_count", 1.0), ("sample_count", "10"),
        ("sample_count", -1), ("sample_count", 0), ("sample_count", 101),
        ("sample_count", 2**53), ("sample_count", m.STORAGE_LIMIT + 1),
    ])
    def test_entry(self, key, value):
        entries = deepcopy(ENTRIES)
        entries[0][key] = value
        with pytest.raises(m.InvalidContribution):
            m.build(entries, **POLICY)

    @pytest.mark.parametrize("limit", [True, 0, 30.0, m.STORAGE_LIMIT + 1])
    def test_invalid_limit(self, limit):
        with pytest.raises(m.InvalidContribution):
            m.build(ENTRIES, **{**POLICY, "sample_limit": limit})

    @pytest.mark.parametrize("where", ["manifest", "entry", "proof", "context", "leaf", "sibling"])
    @pytest.mark.parametrize("extra", [True, False])
    def test_closed_shapes(self, where, extra):
        doc, p = manifest(), proof()
        target = {"manifest": doc, "entry": doc["entries"][0], "proof": p,
                  "context": p["context"], "leaf": p["leaf"], "sibling": p["siblings"][0]}[where]
        if extra:
            target["ledger_event_id"] = OTHER_ID
        else:
            target.pop(next(iter(target)))
        if where in ("manifest", "entry"):
            with pytest.raises((m.InvalidManifest, m.InvalidContribution)):
                m.validate_manifest(doc, **POLICY)
        else:
            with pytest.raises(m.InvalidProof):
                m.verify(p, **reference())

    @pytest.mark.parametrize("identifier", [OTHER_ID, "bad"])
    def test_unknown_update(self, identifier):
        with pytest.raises(m.UnknownUpdate):
            m.build(ENTRIES, **POLICY).proof(identifier)

    @pytest.mark.parametrize("index", range(3))
    def test_cry14_sibling_and_duplicate(self, index):
        p = proof(index)
        p["siblings"][0]["hash"] = OTHER_HASH
        with pytest.raises(m.Mismatch, match="duplicate" if index == 2 else "Root"):
            m.verify(p, **reference(index))

    @pytest.mark.parametrize("position", ["LEFT", "OTHER", "right", None])
    def test_cry15_direction(self, position):
        p = proof()
        p["siblings"][0]["position"] = position
        with pytest.raises(m.InvalidProof):
            m.verify(p, **reference())

    @pytest.mark.parametrize("count", [0, 1, 2, 4, 3.0, True, 2**53])
    def test_cry16_count(self, count):
        p = proof()
        p["context"]["submission_count"] = count
        with pytest.raises(m.InvalidProof):
            m.verify(p, **reference())

    @pytest.mark.parametrize("field,value", CONTEXT_CHANGES)
    def test_cry17_cry18_other_context(self, field, value):
        ctx = {**CTX, field: value}
        other = m.build(ENTRIES, **{**POLICY, "expected_context": ctx})
        assert other.tree_root.hex() == GOLD["tree_root"]
        assert other.committed_root != ROOT
        with pytest.raises(m.Mismatch):
            m.verify(other.proof(ENTRIES[0]["update_id"]), **reference())
        p = proof()
        p["context"][field] = value
        with pytest.raises(m.Mismatch):
            m.verify(p, **{**reference(), "expected_context": ctx})

    @pytest.mark.parametrize("key,value", [
        ("artifact_hash", OTHER_HASH), ("sample_count", 11), ("update_id", OTHER_ID),
        ("submission_id", OTHER_ID), ("hospital_id", OTHER_ID),
    ])
    def test_wrong_leaf(self, key, value):
        p = proof()
        p["leaf"][key] = value
        with pytest.raises(m.Mismatch):
            m.verify(p, **reference())

    @pytest.mark.parametrize("key,value", [
        ("proof_version", 2), ("proof_version", True), ("update_id", OTHER_ID),
        ("leaf_index", -1), ("leaf_index", 3), ("leaf_index", False), ("leaf_index", 1),
        ("leaf_index", 0.0), ("tree_root", OTHER_HASH), ("committed_root", OTHER_HASH),
        ("committed_root", "A" * 64), ("siblings", []), ("siblings", [{}] * 129),
    ])
    def test_bad_proof(self, key, value):
        with pytest.raises((m.InvalidProof, m.Mismatch)):
            m.verify({**proof(), key: value}, **reference())

    @pytest.mark.parametrize("bad", ["g" * 64, "F" * 64, "a" * 63, 0])
    def test_sibling_encoding(self, bad):
        p = proof()
        p["siblings"][1]["hash"] = bad
        with pytest.raises(m.InvalidProof):
            m.verify(p, **reference())

    @pytest.mark.parametrize("indices", [[0], [0, 1, 1], [1, 0]])
    def test_wrong_path(self, indices):
        p = proof()
        p["siblings"] = [p["siblings"][i] for i in indices]
        with pytest.raises((m.InvalidProof, m.Mismatch)):
            m.verify(p, **reference())

    @pytest.mark.parametrize("field", ["expected_context", "expected_update_id", "receipt",
                                        "expected_root"])
    def test_reference_required(self, field):
        with pytest.raises(m.MissingReference):
            m.verify(proof(), **{**reference(), field: None})

    def test_self_consistent_untrusted_tree(self):
        entries = deepcopy(ENTRIES)
        entries[1]["artifact_hash"] = OTHER_HASH
        other = m.build(entries, **POLICY)
        p = other.proof(ENTRIES[0]["update_id"])
        m.verify(p, **{**reference(), "expected_root": other.committed_root})
        with pytest.raises(m.Mismatch):
            m.verify(p, **reference())

    def test_unpaired_leaf_requires_self_even_for_recomputed_roots(self):
        p = proof(2)
        p["siblings"][0]["hash"] = OTHER_HASH
        last = m.parent(bytes.fromhex(GOLD["leaves"][2]), bytes.fromhex(OTHER_HASH))
        tree = m.parent(bytes.fromhex(GOLD["p12"]), last)
        root = sha256(b"\x02" + cj.encode(CTX) + tree).digest()
        p.update(tree_root=tree.hex(), committed_root=root.hex())
        with pytest.raises(m.Mismatch, match="duplicate"):
            m.verify(p, **{**reference(2), "expected_root": root})

    def test_receipt_mismatch_against_valid_path(self):
        wrong = {**ENTRIES[0], "sample_count": 11}
        with pytest.raises(m.Mismatch):
            m.verify(proof(), **{**reference(), "receipt": wrong})

    def test_expected_identity_must_agree_with_receipt(self):
        with pytest.raises(m.MissingReference):
            m.verify(proof(), **{**reference(), "expected_update_id": OTHER_ID})
