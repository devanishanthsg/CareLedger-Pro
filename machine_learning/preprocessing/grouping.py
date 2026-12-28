"""Build compact local group indices without exporting keys or records."""
from array import array
from dataclasses import dataclass
import hashlib
import json

import numpy as np

from .eligibility import DISPOSITION, decide
from .ingestion import SourceError
from .schemas import SCHEMAS


@dataclass(frozen=True, repr=False)
class Population:
    source_size: int
    positions: np.ndarray
    labels: np.ndarray
    groups: np.ndarray


def identifier(text):
    if not isinstance(text, str) or not text.isascii() or not text.isdecimal():
        raise SourceError("Invalid grouping or integrity key")
    return text


def pattern(values):
    """Canonicalize validated fixed-point source strings only for equality."""
    def canonical(value):
        if value == "?":
            return value
        whole, _, fraction = value.removeprefix("+").partition(".")
        magnitude = whole.lstrip("-").lstrip("0") or "0"
        fraction = fraction.rstrip("0")
        sign = "-" if whole.startswith("-") and (magnitude != "0" or fraction) else ""
        return sign + magnitude + ("." + fraction if fraction else "")

    payload = json.dumps([canonical(v) for v in values], separators=(",", ":"))
    return hashlib.sha256(payload.encode("ascii")).digest()


def collect(study, validated):
    """Consume Task 03 validated rows in source order, including ineligible rows."""
    schema = SCHEMAS[study]
    target = schema.fields.index(schema.target)
    patient = study == "readmission"
    if patient:
        discharge = schema.fields.index(DISPOSITION)
        person = schema.fields.index("patient_nbr")
        encounter = schema.fields.index("encounter_id")
    else:
        indices = tuple(schema.fields.index(f) for f in schema.candidates)
    seen = set()
    codes = {}
    positions, labels, groups = array("q"), array("b"), array("q")
    count = 0
    for count, row in enumerate(validated, 1):
        if len(row) != len(schema.fields):
            raise SourceError("Invalid record width")
        if patient:
            key = identifier(row[person])
            event = identifier(row[encounter])
            if event in seen:
                raise SourceError("Duplicate encounter key")
            seen.add(event)
        result = decide(study, row[target], row[discharge] if patient else None)
        if result.reason is not None:
            continue
        if not patient:
            key = pattern(row[i] for i in indices)
        positions.append(count - 1)
        groups.append(codes.setdefault(key, len(codes)))
        labels.append(result.binary)
    return Population(count, np.frombuffer(positions, dtype=np.int64),
                      np.frombuffer(labels, dtype=np.int8), np.frombuffer(groups, dtype=np.int64))
