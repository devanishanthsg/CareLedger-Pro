"""Canonical schema identity for local compatibility checks."""
from dataclasses import asdict
import hashlib
import json
import struct

from .schemas import Specification, check


def canonical(spec):
    check(type(spec) is Specification)
    payload = asdict(spec)
    for field in payload["features"]:
        for key in ("factor", "offset", "replacement"):
            if field[key] is not None:
                field[key] = struct.pack(">d", field[key]).hex()
    return json.dumps(payload, sort_keys=True, ensure_ascii=False,
                      allow_nan=False, separators=(",", ":")).encode("utf-8")


def digest(spec):
    return hashlib.sha256(canonical(spec)).hexdigest()


def require_compatible(expected, candidate):
    def identity(spec):
        check(type(spec) is Specification)
        return (spec.task, spec.version, spec.outputs, spec.dimension,
                spec.dtype, digest(spec))

    if identity(expected) != identity(candidate):
        raise ValueError("Incompatible feature specifications")
