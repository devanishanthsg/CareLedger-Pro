"""Internal M09 admission only. The caller independently supplies trusted expectations."""
from dataclasses import dataclass, field, replace
from math import isfinite

from machine_learning.models import serialization as wire
from machine_learning.models.state import State
from .local_training import Result
from .local_training_config import Policy, carrier
from .partitioning import SITES
from .training_identity import Operation

MAX_TOTAL = 2**53 - 1


class AdmissionError(ValueError):
    """Fixed reasons only, with no contribution data."""


def _require(ok, reason):
    if not ok:
        raise AdmissionError(reason)


@dataclass(frozen=True, slots=True, repr=False)
class Expected:
    operation: Operation
    observations: int


@dataclass(frozen=True, slots=True, repr=False)
class Context:
    expected: tuple[Expected, ...]
    partial: bool = False
    quorum: int = 2


@dataclass(frozen=True, slots=True, repr=False)
class Contribution:
    result: Result
    status: str
    representation: str
    epochs: int
    visits: int


@dataclass(frozen=True, slots=True, repr=False)
class Accepted:
    operation: Operation
    observations: int
    payload: bytes
    update_sha256: str

    def state(self):
        spec, _ = carrier(self.operation.policy)
        return wire.loads(self.payload, spec)


@dataclass(frozen=True, slots=True, repr=False)
class Admission:
    context: Context
    entries: tuple[Accepted, ...]
    total: int
    status: str = field(default="accepted", init=False)

    @property
    def sites(self):
        return tuple(item.operation.site for item in self.entries)


def _count(n):
    _require(type(n) is int and 0 < n <= MAX_TOTAL, "invalid observation count")


def _operation(op):
    _require(type(op) is Operation and type(op.policy) is Policy, "invalid operation")
    # Re-run strict constructors before equality (True == 1 in Python).
    policy = replace(op.policy)
    _require(policy == Policy.resolve(policy.feature, policy.expanded_seed), "unsupported policy")
    return replace(op, policy=policy)


def _context(ctx):
    _require(type(ctx) is Context and type(ctx.expected) is tuple and
             type(ctx.partial) is bool and type(ctx.quorum) is int and
             2 <= ctx.quorum <= len(ctx.expected) <= len(SITES), "invalid roster or quorum")
    expected = {}
    template = None
    for item in ctx.expected:
        _require(type(item) is Expected, "invalid expectation")
        op = _operation(item.operation)
        _require(op.site not in expected, "duplicate expected site")
        if template is None:
            template = op
        _require(op == replace(template, site=op.site), "inconsistent round context")
        _count(item.observations)
        expected[op.site] = Expected(op, item.observations)
    if template.policy.version == 11:
        _require(not ctx.partial and ctx.quorum == len(expected) == 3 and
                 1 <= template.round_number <= 3 and template.parent_version == template.round_number - 1,
                 "expanded round requires full roster and matching parent")
    ordered = tuple(expected[s] for s in SITES if s in expected)
    return Context(ordered, ctx.partial, ctx.quorum), expected


def _snapshot(result, expected):
    spec, config = carrier(expected.operation.policy)
    model = result.state
    _require(type(model) is State and type(model.config) is type(config)
             and replace(model.config) == config, "incompatible carrier")
    model.check(spec)
    # State.check covers schema. Reconstruct to enforce numerical invariants as well.
    checked = State(spec, config, *model.extract())
    payload = wire.dumps(checked)
    _require(0 < len(payload) <= wire.LIMIT and wire.dumps(model) == payload,
             "incompatible serialization")
    decoded = wire.loads(payload, spec)
    digest = wire.fingerprint(decoded)
    _require(type(result.update_sha256) is str and result.update_sha256 == digest,
             "update fingerprint mismatch")
    return Accepted(expected.operation, expected.observations, payload, digest)


def _admit(trusted, submissions):
    context, expected = _context(trusted)
    _require(type(submissions) in (tuple, list) and 0 < len(submissions) <= len(SITES),
             "invalid submission collection")
    accepted = {}
    total = 0
    for item in tuple(submissions):
        _require(type(item) is Contribution and type(item.result) is Result and
                 type(item.status) is str and item.status == "completed" and
                 type(item.representation) is str and item.representation == "full",
                 "complete full state required")
        result = item.result
        op = _operation(result.operation)
        _require(op.site in expected, "unexpected contributor")
        _require(op.site not in accepted, "duplicate site or operation")
        target = expected[op.site]
        _require(op == target.operation, "operation mismatch")
        _count(result.observations)
        _require(result.observations == target.observations, "observation count mismatch")
        _require(type(item.epochs) is int and type(item.visits) is int and
                 item.epochs == result.epochs == target.operation.policy.local_epochs and
                 item.visits == result.visits == target.observations * item.epochs,
                 "execution accounting mismatch")
        _require(type(result.elapsed_seconds) in (int, float) and
                 isfinite(result.elapsed_seconds) and result.elapsed_seconds >= 0,
                 "invalid elapsed time")
        total += target.observations
        _require(total <= MAX_TOTAL, "observation ceiling exceeded")
        accepted[op.site] = _snapshot(result, target)
    _require(len(accepted) >= context.quorum and
             (context.partial or len(accepted) == len(expected)), "participation requirement unmet")
    return Admission(context, tuple(accepted[s] for s in SITES if s in accepted), total)


def admit(trusted, submissions):
    """Return a detached snapshot or reject the entire batch."""
    try:
        return _admit(trusted, submissions)
    except AdmissionError:
        raise
    except (ValueError, TypeError, AttributeError, KeyError, IndexError, ArithmeticError):
        raise AdmissionError("malformed operation or model state") from None


def revalidate(trusted, original, snapshot):
    """Require the original envelopes and independent authority at the next boundary."""
    fresh = admit(trusted, original)
    _require(type(snapshot) is Admission and fresh == snapshot, "admission mismatch")
    return fresh
