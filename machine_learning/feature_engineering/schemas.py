"""Closed, immutable configuration for fixed transforms."""
from dataclasses import dataclass
import math
import re
import unicodedata

from machine_learning.preprocessing.schemas import SCHEMAS
from machine_learning.preprocessing.boundaries import projection


BLOCKED = {
    "target", "label", "outcome", "binary", "binary_outcome", "derived_outcome",
    "id", "patient_id", "encounter_id", "patient_nbr", "group", "group_id",
    "partition", "partition_id", "membership", "split", "client_id", "row_id",
    "fingerprint", "assignment", "eligibility", "discharge_disposition_id",
    *(schema.target.casefold() for schema in SCHEMAS.values()),
}


def check(condition):
    if not condition:
        raise ValueError("Invalid feature definition or input")


def token(value):
    return (type(value) is str and bool(value) and value == value.strip()
            and value.isprintable() and unicodedata.is_normalized("NFC", value))


def number(value):
    check(type(value) in (int, float))
    try:
        result = float(value)
    except OverflowError:
        raise ValueError("Number outside supported range") from None
    check(math.isfinite(result) and (type(value) is float or value == result))
    return result if result else 0.0


def ordered(values):
    check(type(values) in (tuple, list))
    return tuple(values)


@dataclass(frozen=True, slots=True)
class Feature:
    name: str
    kind: str
    meaning: str
    op: str
    outputs: tuple[str, ...]
    categories: tuple[str, ...] = ()
    factor: float | None = None
    offset: float | None = None
    missing_token: str | None = None
    allow_absent: bool = False
    replacement: float | None = None
    unknown_slot: bool = False
    op_version: str = "1"

    def __post_init__(self):
        check(token(self.name) and self.name.casefold() not in BLOCKED)
        check(token(self.meaning) and token(self.op) and token(self.kind))
        check(type(self.op_version) is str and self.op_version == "1")
        check(type(self.allow_absent) is bool and type(self.unknown_slot) is bool)
        for key in ("outputs", "categories"):
            values = ordered(getattr(self, key))
            check(all(map(token, values)) and len(set(values)) == len(values))
            object.__setattr__(self, key, values)
        check(self.missing_token is None or token(self.missing_token))
        missing = self.missing_token is not None or self.allow_absent
        if self.kind == "category":
            check(self.op in ("binary", "one_hot") and self.categories)
            check(self.missing_token not in self.categories)
            check(self.factor is None and self.offset is None and self.replacement is None)
            if self.op == "binary":
                check(len(self.categories) == 2 and not missing and not self.unknown_slot)
                width = 1
            else:
                width = len(self.categories) + missing + self.unknown_slot
        else:
            check(self.kind in ("integer", "real") and not self.categories and not self.unknown_slot)
            check(self.op in ("identity", "scale", "affine", "log1p"))
            check((self.factor is not None) == (self.op in ("scale", "affine")))
            check((self.offset is not None) == (self.op == "affine"))
            check((self.replacement is not None) == missing)
            for key in ("factor", "offset", "replacement"):
                value = getattr(self, key)
                if value is not None:
                    object.__setattr__(self, key, number(value))
            check(self.factor != 0)
            if missing:
                if self.missing_token is not None:
                    try:
                        sentinel = float(self.missing_token)
                    except (ValueError, OverflowError):
                        pass
                    else:
                        check(sentinel != 0)
                check(self.kind != "integer" or self.replacement.is_integer())
                check(self.op != "log1p" or self.replacement >= 0)
            width = 1 + missing
        check(len(self.outputs) == width)


@dataclass(frozen=True, slots=True)
class Specification:
    task: str
    version: str
    features: tuple[Feature, ...]
    dimension: int
    dtype: str = "float32"

    def __post_init__(self):
        check(token(self.task) and token(self.version))
        check(re.fullmatch(r"[1-9][0-9]*(?:\.(?:0|[1-9][0-9]*))*", self.version))
        check(type(self.dtype) is str and self.dtype in ("float32", "float64"))
        features = ordered(self.features)
        check(features and all(type(f) is Feature for f in features))
        object.__setattr__(self, "features", features)
        check(len(set(self.inputs)) == len(features))
        check(type(self.dimension) is int and self.dimension == len(self.outputs))
        check(len(set(self.outputs)) == self.dimension)
        if self.task in SCHEMAS:
            schema = SCHEMAS[self.task]
            check(set(self.inputs) <= {schema.fields[i] for i in projection(schema)})

    @property
    def inputs(self):
        return tuple(f.name for f in self.features)

    @property
    def outputs(self):
        return tuple(name for f in self.features for name in f.outputs)
