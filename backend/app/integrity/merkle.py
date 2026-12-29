"""C20 and offline C21 v1. Supply trusted expectations independently."""

from dataclasses import dataclass
from hashlib import sha256
import re

from .canonical import decode, encode

HOSPITALS = 3
MAX_LEAVES = 1024
STORAGE_LIMIT = 10_000_000
_ID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")
_HASH = re.compile(r"[0-9a-f]{64}")
_IDS = {"hospital_id", "update_id", "submission_id"}
_ENTRY = _IDS | {"artifact_hash", "sample_count"}
_HASHES = {"base_model_hash", "feature_contract_hash", "training_config_hash"}
_CONTEXT = _HASHES | {"manifest_version", "session_id", "round_id", "round_number",
                      "submission_count"}
_PROOF = {"proof_version", "update_id", "context", "leaf", "leaf_index", "siblings",
          "tree_root", "committed_root"}


class IntegrityError(ValueError):
    """Static error category. Do not echo input."""


class InvalidManifest(IntegrityError):
    pass


class InvalidContribution(IntegrityError):
    pass


class DuplicateIdentity(IntegrityError):
    pass


class InvalidTree(IntegrityError):
    pass


class UnknownUpdate(IntegrityError):
    pass


class InvalidProof(IntegrityError):
    pass


class Mismatch(IntegrityError):
    pass


class MissingReference(IntegrityError):
    pass


def _shape(obj, fields, error):
    if (type(obj) is not dict or len(obj) != len(fields)
            or any(type(k) is not str or len(k) > 32 or k not in fields for k in obj)):
        raise error("Invalid object fields")


def _integer(value, low, high):
    return type(value) is int and low <= value <= high


def _id(value):
    return type(value) is str and len(value) == 36 and _ID.fullmatch(value) is not None


def _hash(value):
    return type(value) is str and len(value) == 64 and _HASH.fullmatch(value) is not None


def _context(obj, error):
    _shape(obj, _CONTEXT, error)
    if not (_integer(obj["manifest_version"], 1, 1)
            and _integer(obj["submission_count"], HOSPITALS, HOSPITALS)
            and _integer(obj["round_number"], 1, 100)
            and _id(obj["session_id"]) and _id(obj["round_id"])
            and all(_hash(obj[k]) for k in _HASHES)):
        raise error("Invalid round context")


def _entry(obj, sample_limit, error=InvalidContribution):
    _shape(obj, _ENTRY, error)
    if not (_integer(sample_limit, 1, STORAGE_LIMIT)
            and _integer(obj["sample_count"], 1, sample_limit)
            and all(_id(obj[k]) for k in _IDS) and _hash(obj["artifact_hash"])):
        raise error("Invalid contribution or profile limit")


def _leaf(entry):
    return sha256(b"\x00" + encode(entry)).digest()


def _digest(node):
    if type(node) is not bytes or len(node) != 32:
        raise InvalidTree("Expected a raw SHA-256 digest")
    return node


def parent(left: bytes, right: bytes) -> bytes:
    return sha256(b"\x01" + _digest(left) + _digest(right)).digest()


def tree_levels(leaves: list[bytes] | tuple[bytes, ...]) -> tuple[tuple[bytes, ...], ...]:
    """Generic raw digest tree. Duplicate unpaired nodes only during hashing."""
    if type(leaves) not in (list, tuple) or not 1 <= len(leaves) <= MAX_LEAVES:
        raise InvalidTree("Invalid tree size")
    level = tuple(_digest(node) for node in leaves)
    levels = [level]
    while len(level) > 1:
        level = tuple(parent(level[i], level[min(i + 1, len(level) - 1)])
                      for i in range(0, len(level), 2))
        levels.append(level)
    return tuple(levels)


def _bind(context_bytes, root):
    return sha256(b"\x02" + context_bytes + root).digest()


@dataclass(frozen=True, slots=True)
class Commitment:
    manifest_bytes: bytes
    context_bytes: bytes
    manifest_digest: bytes
    levels: tuple[tuple[bytes, ...], ...]
    committed_root: bytes

    @property
    def tree_root(self) -> bytes:
        return self.levels[-1][0]

    def proof(self, update_id: str) -> dict:
        """Return a detached offline proof for one contribution only."""
        if not _id(update_id):
            raise UnknownUpdate("Invalid update identity")
        for index, entry in enumerate(decode(self.manifest_bytes)["entries"]):
            if entry["update_id"] == update_id:
                break
        else:
            raise UnknownUpdate("Update absent")
        siblings = []
        cursor = index
        for level in self.levels[:-1]:
            other = min(cursor ^ 1, len(level) - 1)
            siblings.append({"position": "LEFT" if cursor % 2 else "RIGHT",
                             "hash": level[other].hex()})
            cursor //= 2
        return {"proof_version": 1, "update_id": update_id, "context": decode(self.context_bytes),
                "leaf": entry, "leaf_index": index, "siblings": siblings,
                "tree_root": self.tree_root.hex(), "committed_root": self.committed_root.hex()}


def _commit(entries, context, enrolled, sample_limit, *, finalized):
    _context(context, InvalidManifest)
    if type(enrolled) not in (list, tuple, set, frozenset) or len(enrolled) != HOSPITALS:
        raise InvalidManifest("Three enrolled hospitals required")
    if not all(_id(h) for h in enrolled) or len(set(enrolled)) != HOSPITALS:
        raise InvalidManifest("Invalid enrollment")
    if type(entries) is not list or len(entries) != HOSPITALS:
        raise InvalidManifest("Three entries required")
    for entry in entries:
        _entry(entry, sample_limit)
    for key in _IDS:
        if len({e[key] for e in entries}) != HOSPITALS:
            raise DuplicateIdentity("Repeated contribution identity")
    if {e["hospital_id"] for e in entries} != set(enrolled):
        raise InvalidManifest("Enrollment mismatch")
    ordered = sorted(entries, key=lambda e: e["hospital_id"].encode("ascii"))
    if finalized and ordered != entries:
        raise InvalidManifest("Noncanonical entry order")
    document = encode({**context, "entries": ordered})
    context_bytes = encode(context)
    levels = tree_levels([_leaf(e) for e in ordered])
    return Commitment(document, context_bytes, sha256(b"CLP/MANIFEST/1\x00" + document).digest(),
                      levels, _bind(context_bytes, levels[-1][0]))


def build(entries: list[dict], *, expected_context: dict, enrolled, sample_limit: int) -> Commitment:
    """Construct from accepted entries using the workflow's trusted context."""
    return _commit(entries, expected_context, enrolled, sample_limit, finalized=False)


def validate_manifest(manifest: dict, *, expected_context: dict, enrolled,
                      sample_limit: int) -> Commitment:
    """Validate finalized order and recompute commitments without repairing input."""
    _shape(manifest, _CONTEXT | {"entries"}, InvalidManifest)
    context = {k: manifest[k] for k in _CONTEXT}
    _context(context, InvalidManifest)
    _context(expected_context, MissingReference)
    if context != expected_context:
        raise InvalidManifest("Unexpected round context")
    return _commit(manifest["entries"], context, enrolled, sample_limit, finalized=True)


def verify(proof: dict, *, expected_context: dict, expected_update_id: str,
           receipt: dict, expected_root: bytes, sample_limit: int) -> None:
    """Return normally only on membership against the supplied trusted reference."""
    _context(expected_context, MissingReference)
    _entry(receipt, sample_limit, MissingReference)
    if (not _id(expected_update_id) or receipt["update_id"] != expected_update_id
            or type(expected_root) is not bytes or len(expected_root) != 32):
        raise MissingReference("Missing or inconsistent trusted reference")

    _shape(proof, _PROOF, InvalidProof)
    _context(proof["context"], InvalidProof)
    _entry(proof["leaf"], sample_limit, InvalidProof)
    index = proof["leaf_index"]
    width = proof["context"]["submission_count"]
    path = proof["siblings"]
    if not (_integer(proof["proof_version"], 1, 1) and _id(proof["update_id"])
            and _integer(index, 0, width - 1)
            and type(path) is list and len(path) == (width - 1).bit_length()
            and _hash(proof["tree_root"]) and _hash(proof["committed_root"])):
        raise InvalidProof("Invalid proof header or path length")
    if (proof["update_id"] != expected_update_id or proof["leaf"] != receipt
            or proof["context"] != expected_context):
        raise Mismatch("Unexpected contribution or context")

    node = _leaf(proof["leaf"])
    for sibling in path:
        _shape(sibling, {"position", "hash"}, InvalidProof)
        direction = "LEFT" if index % 2 else "RIGHT"
        if (type(sibling["position"]) is not str or sibling["position"] != direction
                or not _hash(sibling["hash"])):
            raise InvalidProof("Invalid sibling")
        other = bytes.fromhex(sibling["hash"])
        if (index ^ 1) >= width and other != node:
            raise Mismatch("Invalid duplicate-last digest")
        node = parent(other, node) if index % 2 else parent(node, other)
        index //= 2
        width = (width + 1) // 2

    root = _bind(encode(expected_context), node)
    if (node.hex() != proof["tree_root"] or root.hex() != proof["committed_root"]
            or root != expected_root):
        raise Mismatch("Root mismatch")
