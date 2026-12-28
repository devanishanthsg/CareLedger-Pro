"""Strict canonical local JSON. Only the expected feature space can be loaded."""
from dataclasses import asdict
from hashlib import sha256
import json
import math
import re
import struct

import numpy as np

from .config import Config, require
from .state import State, config_type, identity


LIMIT = 16 * 1024


def _encode(value):
    return struct.pack(">d", value if value else 0.0).hex()


def _decode(value):
    require(type(value) is str and re.fullmatch("[0-9a-f]{16}", value))
    number = struct.unpack(">d", bytes.fromhex(value))[0]
    require(math.isfinite(number))
    return number


def dumps(state):
    require(type(state) is State)
    w, b = state.extract()
    config = {k: _encode(v) if type(v) is float else v for k, v in asdict(state.config).items()}
    payload = dict(identity(state.spec), config=config, coef=[list(map(_encode, w[0]))],
                   intercept=[_encode(b[0])])
    data = json.dumps(payload, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")
    require(len(data) <= LIMIT)
    return data


def fingerprint(state):
    return sha256(dumps(state)).hexdigest()


def _unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result)
        result[key] = value
    return result


def _reject(value):
    raise ValueError("Unsupported JSON number")


def loads(data, expected):
    require(type(data) is bytes and 0 < len(data) <= LIMIT)
    try:
        obj = json.loads(data.decode("utf-8"), object_pairs_hook=_unique,
                         parse_float=_reject, parse_constant=_reject)
        meta = identity(expected)
        require(type(obj) is dict and set(obj) == set(meta) | {"config", "coef", "intercept"})
        require(all(obj[k] == v for k, v in meta.items()))
        options = obj["config"]
        validator = config_type(expected)
        require(type(options) is dict and set(options) == set(asdict(validator())))
        for key in ("eta0", "alpha", "threshold"):
            options[key] = _decode(options[key])
        config = validator(**options)
        coef, bias = obj["coef"], obj["intercept"]
        require(type(coef) is list and len(coef) == 1 and type(coef[0]) is list)
        require(len(coef[0]) == expected.dimension and type(bias) is list and len(bias) == 1)
        result = State(expected, config, np.array([list(map(_decode, coef[0]))]),
                       np.array([_decode(bias[0])]))
        require(dumps(result) == data)
        return result
    except (ValueError, RecursionError, TypeError, OverflowError):
        raise ValueError("Malformed or incompatible model payload") from None
