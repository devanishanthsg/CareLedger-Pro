"""The printable, non-null, non-boolean CJ1 subset used by N11."""

import json
import re

MAX_SAFE = 9_007_199_254_740_991
MAX_BYTES = 4096
MAX_VALUES = 128
MAX_DEPTH = 8
_KEY = re.compile(r"[a-z][a-z0-9_]*")


class InvalidCJ1(ValueError):
    def __init__(self):
        super().__init__("Invalid or oversized CJ1 document")


def encode(value: object) -> bytes:
    """Validate native JSON values, then serialize. Schema checks are separate."""
    remaining = MAX_VALUES
    budget = MAX_BYTES
    stack = [(value, 0)]
    while stack:
        item, depth = stack.pop()
        remaining -= 1
        if remaining < 0:
            raise InvalidCJ1()
        if type(item) is int:
            if not -MAX_SAFE <= item <= MAX_SAFE:
                raise InvalidCJ1()
        elif type(item) is str:
            budget -= len(item)
            if budget < 0 or not item.isascii() or not item.isprintable():
                raise InvalidCJ1()
        elif type(item) in (dict, list):
            if depth >= MAX_DEPTH or len(item) + len(stack) > remaining:
                raise InvalidCJ1()
            if type(item) is dict:
                for key in item:
                    if type(key) is not str or len(key) > budget or not _KEY.fullmatch(key):
                        raise InvalidCJ1()
                    budget -= len(key)
                children = item.values()
            else:
                children = item
            stack.extend((child, depth + 1) for child in children)
        else:
            raise InvalidCJ1()
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=False, allow_nan=False).encode("ascii")
    if len(raw) > MAX_BYTES:
        raise InvalidCJ1()
    return raw


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise InvalidCJ1()
    return result


def _integer(token):
    if token == "-0" or len(token) > 17:
        raise InvalidCJ1()
    return int(token)


def _reject(_):
    raise InvalidCJ1()


def decode(raw: bytes) -> dict:
    """Accept only a canonical CJ1 object. Bound structure before json.loads."""
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_BYTES or not raw.isascii():
        raise InvalidCJ1()
    quoted = escaped = False
    depth = separators = 0
    for byte in raw:
        if quoted:
            if escaped:
                escaped = False
            elif byte == 92:
                escaped = True
            elif byte == 34:
                quoted = False
        elif byte == 34:
            quoted = True
        elif byte in b"[{":
            depth += 1
            if depth > MAX_DEPTH:
                raise InvalidCJ1()
        elif byte in b"]}":
            depth -= 1
            if depth < 0:
                raise InvalidCJ1()
        elif byte in b",:":
            separators += 1
            if separators > 2 * MAX_VALUES:
                raise InvalidCJ1()
    try:
        obj = json.loads(raw.decode("ascii"), object_pairs_hook=_object, parse_int=_integer,
                         parse_float=_reject, parse_constant=_reject)
    except ValueError:
        raise InvalidCJ1() from None
    if type(obj) is not dict or encode(obj) != raw:
        raise InvalidCJ1()
    return obj
