"""Synthetic round inputs. Only the pinned public JSON is read from N11."""
from hashlib import sha256
import json
import subprocess

from wire import b64, cj, decode, domain, require, sha, sign, transaction, uid

VECTOR = "2c81871108fc0cf6a8a6e138f3ca62b0f654b251:contracts/fixtures/merkle-v1.json"
ANCHORS = (
    "ca15197a8f5c8175cf9b9a283653a9a23cd07a567dfe8490b5d309d9dfffdb38",
    "e6143092b50cac208c3591f5dc5639d1d90906666af0727459cc95461fa7fb11",
    "4ee4f1dbec080f34c8bf1e1ae2febccbc3f28d14edfc95d4dc340e1da5ffe0ee",
)


def commitments(context, entries):
    """Three fixed synthetic records only. No enrollment or authorization API."""
    a, b, c = [sha256(b"\x00" + cj(entry)).digest() for entry in entries]

    def parent(left, right):
        return sha256(b"\x01" + left + right).digest()

    tree = parent(parent(a, b), parent(c, c))
    return (sha(domain("CLP/MANIFEST/1", dict(context, entries=entries))),
            tree.hex(), sha(b"\x02" + cj(context) + tree))


def experiment(chain):
    raw = subprocess.check_output(["git", "show", VECTOR], timeout=15)
    f = json.loads(raw)
    first = decode(f["context_cj1"].encode())
    entries = [decode(e.encode()) for e in f["entry_cj1"]]
    require(f["synthetic"] is True and first["submission_count"] == len(entries) == 3
            and first["round_number"] == first["manifest_version"] == 1
            and cj(dict(first, entries=entries)).decode() == f["manifest_cj1"]
            and commitments(first, entries) == ANCHORS
            and tuple(f[k] for k in ("manifest_digest", "tree_root", "committed_root")) == ANCHORS,
            "N11 fixture mismatch")
    result = []
    for n in range(5):
        tx = transaction(n)
        tx["chain_id"] = chain
        p = tx["payload"]
        for k in ("session_id", "feature_contract_hash", "training_config_hash"):
            p[k] = first[k]
        if n == 0:
            p.update(target_rounds=4, model_hash=first["base_model_hash"])
        else:
            if n > 1:
                # Preserve enrollment, assign fresh update, submission and artifact references.
                entries = [dict(e, update_id=uid(1000*n+i), submission_id=uid(1000*n+10+i),
                                artifact_hash=sha(f"synthetic-{n}-{i}".encode()))
                           for i, e in enumerate(entries)]
            p.update(base_model_hash=result[-1]["payload"]["model_hash"],
                     round_id=first["round_id"] if n == 1 else uid(100+n))
            context = {k: p[k] for k in first}
            for field in ("hospital_id", "update_id", "submission_id"):
                require(len({e[field] for e in entries}) == 3, "duplicate synthetic contribution")
            manifest, tree, bound = commitments(context, entries)
            require(tree != bound and ((context == first) == (n == 1)), "context")
            p.update(manifest_hash=manifest, merkle_root=bound)
            if n == 1:
                require((manifest, tree, bound) == ANCHORS, "first round binding")
        result.append(tx)
    return result


def negatives(txs, key, replay):
    """Use the round-two candidate after round one, before any later acceptance."""
    valid = sign(key, txs[2])
    yield "chain", sign(key, dict(txs[2], chain_id="different-dev-chain"))
    yield "signer", sign(key, dict(txs[2], signer_id="unauthorized"))
    yield "signature", cj(dict(decode(valid), event_id=uid(555)))
    yield "signature", cj(dict(decode(valid), signature=b64(bytes(64))))
    yield "CJ1", b'{"sequence":3,' + valid[1:]
    yield "envelope", sign(key, dict(txs[2], transaction_version=2))
    yield "sequence", sign(key, dict(txs[2], sequence=4))
    for reason, fields in (("base", dict(base_model_hash=sha(b"wrong"))),
                           ("participants", dict(submission_count=2)),
                           ("progress", dict(round_number=3))):
        yield reason, sign(key, dict(txs[2], payload=dict(txs[2]["payload"], **fields)))
    yield "conflict", sign(key, dict(txs[2], event_id=txs[1]["event_id"]))
    yield "oversize", valid.ljust(4097)
    yield "duplicate", sign(key, dict(txs[1], sequence=3))
    yield "replay", replay
