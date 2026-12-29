"""Local consistency verification against independently supplied round evidence."""
from dataclasses import fields, is_dataclass, replace

from machine_learning.models import serialization as wire
from . import admission, aggregation
from .local_training_config import Policy, carrier


class VerificationError(ValueError):
    """No submitted values in failure messages."""


def _matches(expected, supplied):
    # Ordinary equality alone accepts True for 1 and bytearray for bytes.
    if type(supplied) is not type(expected):
        return False
    if is_dataclass(expected):
        return all(_matches(getattr(expected, f.name), getattr(supplied, f.name))
                   for f in fields(expected))
    if type(expected) is tuple:
        return len(expected) == len(supplied) and all(
            _matches(x, y) for x, y in zip(expected, supplied, strict=True))
    return expected == supplied


def verify_candidate(candidate, trusted, original, *, snapshot=None):
    """Return True only after complete verification. Reject with a fixed diagnostic."""
    try:
        if (type(candidate) is not aggregation.Candidate or type(candidate.policy) is not Policy
                or type(candidate.payload) is not bytes or not 0 < len(candidate.payload) <= wire.LIMIT
                or candidate.verified is not True):
            raise VerificationError
        replace(candidate.policy)  # enforce strict policy field types
        if snapshot is not None:
            fresh = admission.revalidate(trusted, original, snapshot)
            if not _matches(fresh, snapshot):
                raise VerificationError
        # aggregate performs fresh admission even when no snapshot was supplied.
        expected = aggregation.aggregate(trusted, original, snapshot=snapshot)
        spec, config = carrier(expected.policy)
        state = candidate.state()
        state.check(spec)
        if (state.config != config or wire.dumps(state) != candidate.payload
                or wire.fingerprint(state) != candidate.fingerprint
                or not _matches(expected, candidate)):
            raise VerificationError
    except (ValueError, TypeError, AttributeError, KeyError, IndexError, ArithmeticError):
        raise VerificationError("candidate or round evidence rejected") from None
    return True
