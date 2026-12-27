"""Restricted CJ1 and deterministic synthetic inputs for the local experiment."""
import base64
import hashlib
import json
import re
import uuid

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

CHAIN = "careledger-dev"
SIGNER = "coordinator-dev"
INIT = "SESSION_INITIALIZED"
ROUND = "ROUND_MODEL_COMMITTED"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(x, depth=0):
    require(depth <= 12, "nesting")
    if type(x) is dict:
        for k, v in x.items():
            require(re.fullmatch("[a-z][a-z0-9_]*", k), "name")
            validate(v, depth + 1)
    elif type(x) is list:
        for v in x:
            validate(v, depth + 1)
    elif type(x) is str:
        require(all(32 <= ord(c) <= 126 for c in x), "ASCII")
    elif type(x) is int:
        require(abs(x) < 2**53, "integer")
    else:
        require(type(x) is bool, "no floats or nulls in v1")


def cj(x):
    validate(x)
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("ascii")


def decode(raw):
    require(len(raw) <= 4096, "size")

    def pairs(items):
        obj = dict(items)
        require(len(obj) == len(items), "duplicate")
        return obj

    obj = json.loads(raw.decode("utf8"), object_pairs_hook=pairs)
    require(type(obj) is dict and cj(obj) == raw, "noncanonical")
    return obj


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def domain(label, obj):
    return label.encode("ascii") + b"\0" + cj(obj)


def b64(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def un64(s, size):
    raw = base64.b64decode(s + "=" * (-len(s) % 4), altchars=b"-_", validate=True)
    require(len(raw) == size and b64(raw) == s, "noncanonical base64url")
    return raw


def logical(tx):
    return {k: tx[k] for k in ("transaction_version", "chain_id", "event_id", "event_type", "payload")}


def digest(tx):
    return sha(domain("CLP/EVENT/1", logical(tx)))


def message(tx):
    return domain("CLP/TX-SIGN/1", {k: v for k, v in tx.items() if k != "signature"})


def sign(key, tx):
    signed = dict(tx, signature=b64(key.sign(message(tx))))
    raw = cj(signed)
    require(len(raw) <= 4096, "signed size")
    return raw


def uid(i):
    return str(uuid.UUID(int=i, version=4))


def synthetic(label):
    return sha(("N09-A synthetic " + label).encode("ascii"))


def transaction(n):
    p = dict(session_id=uid(1), model_version=n, model_hash=synthetic(f"model {n}"),
             feature_contract_hash=synthetic("features"), training_config_hash=synthetic("config"))
    if n == 0:
        p.update(initial_model_id=uid(10), required_participants=3, target_rounds=5,
                 model_format_version=1)
    else:
        p.update(round_id=uid(100+n), round_number=n, base_model_id=uid(9+n),
                 base_model_hash=synthetic(f"model {n-1}"), result_model_id=uid(10+n),
                 submission_count=3, manifest_version=1, manifest_hash=synthetic(f"manifest {n}"),
                 merkle_root=synthetic(f"root {n}"))
    return dict(transaction_version=1, chain_id=CHAIN, event_id=uid(200+n),
                event_type=ROUND if n else INIT, signer_id=SIGNER, sequence=1+n, payload=p)


def fixture():
    # PUBLIC TEST VECTOR ONLY. Never provision this signer on the node.
    key = Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
    unsigned = transaction(0)
    signed = sign(key, unsigned)
    special = {"z": [True, False, -1, 0, 9007199254740991, {"a": '<&>/"\\'}], "a": 1}
    return dict(public_key=b64(key.public_key().public_bytes_raw()), special=cj(special).decode(),
                logical=cj(logical(unsigned)).decode(), digest=digest(unsigned),
                unsigned=cj(unsigned).decode(), message_hex=message(unsigned).hex(),
                signed=signed.decode(), tx_hash=sha(signed))
