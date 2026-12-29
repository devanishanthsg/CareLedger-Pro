"""M09 full-state candidate computation. No training, persistence or version issuance."""
from dataclasses import dataclass, field
from math import fsum, isfinite

import numpy as np

from machine_learning.models import serialization as wire
from machine_learning.models.state import State
from . import admission
from .local_training_config import Policy, carrier


@dataclass(frozen=True, slots=True, repr=False)
class Candidate:
    policy: Policy
    session: str
    scenario: str
    round_number: int
    parent_version: int
    parent_sha256: str
    sites: tuple[str, ...]
    total: int
    weights: tuple[float, ...]
    payload: bytes
    fingerprint: str
    aggregation_policy: str = field(default="m09-full-sample-v1", init=False)
    verified: bool = field(default=True, init=False)

    def state(self):
        spec, _ = carrier(self.policy)
        return wire.loads(self.payload, spec)


def _rounded_mean(values, counts, total):
    """Exact binary64 inputs have power-of-two denominators. Round once at division."""
    ratios = [x.as_integer_ratio() for x in values]
    common = max(d for _, d in ratios)
    numerator = sum(n * p * (common // d)
                    for n, (p, d) in zip(counts, ratios, strict=True))
    return numerator / (total * common)


def _coordinate(values, counts, total, weights):
    """Private kernel for one coordinate of admitted finite states."""
    low, high = min(values), max(values)
    if low == high:
        return low if low else 0.0
    scale = max(abs(low), abs(high))
    estimate = scale * fsum(w * (v / scale)
                            for w, v in zip(weights, values, strict=True))
    # At most three terms. Certify even plausible in-range results after cancellation.
    rounded = _rounded_mean(values, counts, total)
    value = estimate if estimate == rounded else rounded
    if not isfinite(value) or not low <= value <= high:
        raise ValueError("invalid candidate coordinate")
    return value if value else 0.0


def aggregate(trusted, original, *, snapshot=None):
    """Freshly admit original contributions, optionally reconciling a previous snapshot."""
    batch = (admission.admit(trusted, original) if snapshot is None
             else admission.revalidate(trusted, original, snapshot))
    counts = tuple(entry.observations for entry in batch.entries)
    total = sum(counts)
    if total != batch.total or not 0 < total <= admission.MAX_TOTAL:
        raise ValueError("invalid admitted total")
    weights = tuple(n / total for n in counts)
    if (not all(isfinite(w) and 0 < w <= 1 for w in weights)
            or abs(fsum(weights) - 1.0) > 1e-15):
        raise ValueError("invalid normalized weights")

    # Admission guarantees common lineage. Do not propagate site-specific execution data.
    op = batch.entries[0].operation
    spec, config = carrier(op.policy)
    arrays = [entry.state().extract() for entry in batch.entries]

    def mean(values):
        return _coordinate(tuple(map(float, values)), counts, total, weights)

    coef = np.array([[mean(w[0, j] for w, _ in arrays) for j in range(spec.dimension)]],
                    dtype=np.float64)
    bias = np.array([mean(b[0] for _, b in arrays)], dtype=np.float64)
    state = State(spec, config, coef, bias)
    state.check(spec)
    payload = wire.dumps(state)
    checked = wire.loads(payload, spec)
    if checked.config != config or wire.dumps(checked) != payload:
        raise ValueError("candidate round trip failed")
    return Candidate(op.policy, op.session, op.scenario, op.round_number, op.parent_version,
                     op.parent_sha256, batch.sites, total, weights, payload, wire.fingerprint(checked))
