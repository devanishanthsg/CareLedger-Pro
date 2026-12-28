"""Row-at-a-time execution without fitting, logging or storage."""
from collections.abc import Mapping
from decimal import Decimal
import math
import re

import numpy as np

from machine_learning.preprocessing.boundaries import VerifiedPartitions
from .schemas import Specification, check, number, token


NUMERIC = re.compile(r"[+-]?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
ABSENT = object()


def _numeric(field, value):
    if type(value) is str:
        check(NUMERIC.fullmatch(value))
        exact = Decimal(value)
        value = number(float(exact))
        check(value != 0 or exact.is_zero())
        if field.kind == "integer":
            check(exact == int(value))
    else:
        value = number(value)
    check(field.kind != "integer" or value.is_integer())
    if field.op == "log1p":
        check(value >= 0)
        return math.log1p(value)
    if field.op in ("scale", "affine"):
        value *= field.factor
        check(math.isfinite(value))
        if field.op == "affine":
            value += field.offset
    check(math.isfinite(value))
    return value


def _write(field, value, out):
    missing = value is ABSENT
    if missing:
        check(field.allow_absent)
    elif type(value) is str:
        missing = value == field.missing_token

    if field.kind != "category":
        out[0] = _numeric(field, field.replacement if missing else value)
        if len(out) == 2:
            out[1] = missing
        return

    if missing:
        index = len(field.categories)
    else:
        check(token(value))
        if value in field.categories:
            index = field.categories.index(value)
        else:
            check(field.unknown_slot)
            index = len(out) - 1
    if field.op == "binary":
        out[0] = index
    else:
        out[index] = 1


def vector(spec, record):
    """Strict selected input. No implicit projection or category discovery."""
    check(type(spec) is Specification and isinstance(record, Mapping))
    allowed = set(spec.inputs)
    check(all(type(key) is str and key in allowed for key in record))
    result = np.zeros(spec.dimension, dtype=spec.dtype)
    start = 0
    try:
        with np.errstate(over="raise", invalid="raise", under="raise"):
            for field in spec.features:
                end = start + len(field.outputs)
                _write(field, record.get(field.name, ABSENT), result[start:end])
                start = end
    except ArithmeticError:
        raise ValueError("Invalid numerical transformation") from None
    check(np.isfinite(result).all())
    return result


def verified_vectors(session, spec, partition):
    """Exhaust the iterator to complete M02 end-of-stream integrity checks."""
    check(type(session) is VerifiedPartitions and type(spec) is Specification)
    binding = session.binding(spec.task)
    names = tuple(item[0] for item in binding.features)
    check(set(spec.inputs) <= set(names))
    indices = tuple((key, names.index(key)) for key in spec.inputs)
    for row in session.predictors(binding, partition):
        check(len(row) == len(names))
        yield vector(spec, {key: row[i] for key, i in indices})
