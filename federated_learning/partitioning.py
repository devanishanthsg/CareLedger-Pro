"""Synthetic whole-group allocation. No dataset access or training authority."""
from dataclasses import dataclass, field
from fractions import Fraction
from hashlib import sha256
import json
import re

SITES = ("sim-a", "sim-b", "sim-c")
SEED = 7101
VERSION = 1
SHARE = Fraction(2, 100)
RATE = Fraction(3, 100)


class Infeasible(ValueError):
    """Necessary condition violated."""


class Unsatisfied(ValueError):
    """Candidate outside policy. No conclusion about other assignments."""


def targets(scenario, seed):
    if type(seed) is not int or seed != SEED or type(scenario) is not str:
        raise ValueError("unsupported configuration")
    if scenario == "iid-proxy":
        return (10, 10, 10)
    if scenario == "quantity-skew":
        return (15, 9, 6)
    raise ValueError("unknown scenario")


@dataclass(frozen=True, slots=True, repr=False)
class Group:
    key: str
    negative: int
    positive: int

    def __post_init__(self):
        if type(self.key) is not str or not re.fullmatch("[a-z][a-z0-9-]{0,63}", self.key):
            raise ValueError("invalid opaque key")
        if any(type(n) is not int or not 0 <= n < 2**63
               for n in (self.negative, self.positive)) or not self.total:
            raise ValueError("invalid group counts")

    @property
    def total(self):
        return self.negative + self.positive


def _index(groups):
    result = {}
    for group in groups:
        if type(group) is not Group or group.key in result:
            raise ValueError("expected unique group summaries")
        result[group.key] = group
    if len(result) < 3:
        raise Infeasible("too few groups")
    for name in ("negative", "positive"):
        if sum(getattr(g, name) > 0 for g in result.values()) < 3:
            raise Infeasible("insufficient class-bearing groups")
    return result


@dataclass(frozen=True, slots=True)
class Summary:
    site: str
    groups: int
    observations: int
    negative: int
    positive: int
    share: Fraction
    prevalence: Fraction
    share_gap: Fraction
    prevalence_gap: Fraction


@dataclass(frozen=True, slots=True)
class Allocation:
    scenario: str
    summaries: tuple[Summary, ...]
    membership: tuple[tuple[str, str], ...] = field(repr=False)
    private: bytes = field(repr=False)

    @property
    def fingerprint(self):
        return sha256(self.private).hexdigest()


def verify(groups, scenario, membership, *, seed=SEED):
    """Recompute from source summaries without trusting placement counters."""
    weights = targets(scenario, seed)
    source = _index(groups)
    seen = {}
    counts = {s: [0, 0, 0] for s in SITES}
    for pair in membership:
        if type(pair) is not tuple or len(pair) != 2:
            raise ValueError("invalid assignment")
        key, site = pair
        if (type(key) is not str or key not in source or key in seen
                or type(site) is not str or site not in counts):
            raise ValueError("invalid membership")
        seen[key] = site
        row = counts[site]
        row[0] += 1
        row[1] += source[key].negative
        row[2] += source[key].positive

    neg = sum(g.negative for g in source.values())
    pos = sum(g.positive for g in source.values())
    total = neg + pos
    if seen.keys() != source.keys() or tuple(map(sum, zip(*counts.values()))) != (
            len(source), neg, pos):
        raise ValueError("conservation failed")

    summaries = []
    for site, weight in zip(SITES, weights):
        size, n, p = counts[site]
        if not n or not p:
            raise Unsatisfied("empty or single-class site")
        share, rate = Fraction(n + p, total), Fraction(p, n + p)
        gap = abs(share - Fraction(weight, 30))
        drift = abs(rate - Fraction(pos, total))
        if gap > SHARE or drift > RATE:
            raise Unsatisfied("outside share or prevalence tolerance")
        summaries.append(Summary(site, size, n + p, n, p, share, rate, gap, drift))

    pairs = tuple(sorted(seen.items()))
    payload = dict(algorithm="whole-group-sha256", version=VERSION, scenario=scenario,
                   seed=seed, sites=SITES, targets=[str(Fraction(w, 30)) for w in weights],
                   policy=dict(share=str(SHARE), prevalence=str(RATE), both_classes=True),
                   groups=[(k, source[k].negative, source[k].positive, s) for k, s in pairs])
    private = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("ascii")
    return Allocation(scenario, tuple(summaries), pairs, private)


def authenticate(groups, scenario, private, trusted_digest):
    """Require exact replay, canonical bytes and an independently trusted digest."""
    if type(private) is not bytes or type(trusted_digest) is not str:
        raise ValueError("invalid evidence")
    expected = allocate(groups, scenario)
    if expected.private != private or expected.fingerprint != trusted_digest:
        raise ValueError("assignment mismatch")
    return expected


def allocate(groups, scenario, *, seed=SEED):
    weights = targets(scenario, seed)
    source = _index(groups)

    def rank(domain, key):
        return sha256(f"m07-v1/{seed}/{domain}/{key}".encode("ascii")).digest(), key

    ordered = sorted(source.values(), key=lambda g: (-g.total, rank("group", g.key)))
    order = sorted(range(3), key=lambda i: rank("site", SITES[i]))
    totals = tuple(sum(getattr(g, name) for g in ordered)
                   for name in ("total", "negative", "positive"))
    # All weights have denominator 30. Scale squared distances to integers.
    product = totals[0] * totals[1] * totals[2]
    scales = [(product // d)**2 for d in totals]
    caps = [int((Fraction(w, 30) + SHARE) * totals[0]) for w in weights]
    if ordered[0].total > max(caps) or sum(caps) < totals[0]:
        raise Infeasible("insufficient capacity")

    counts = [[0, 0, 0] for _ in SITES]
    remaining = [sum(g.negative > 0 for g in ordered), sum(g.positive > 0 for g in ordered)]
    processed = [0, 0, 0]
    pairs = []
    for g in ordered:
        delta = (g.total, g.negative, g.positive)
        for j in (1, 2):
            remaining[j-1] -= int(delta[j] > 0)
        # Track each target against the prefix including the incoming group.
        for j in range(3):
            processed[j] += delta[j]
        costs = {}
        for i in order:
            if counts[i][0] + g.total > caps[i]:
                continue
            if any(sum(row[j] == 0 for row in counts)
                   - int(not counts[i][j] and delta[j] > 0) > remaining[j-1]
                   for j in (1, 2)):
                continue
            # Expand the squared error. The quadratic increment is site-independent.
            costs[i] = sum((30 * counts[i][j] - weights[i] * processed[j])
                           * delta[j] * scales[j] for j in range(3))
        if not costs:
            raise Unsatisfied("greedy path exhausted")
        chosen = min(costs, key=costs.get)
        pairs.append((g.key, SITES[chosen]))
        for j in range(3):
            counts[chosen][j] += delta[j]
    return verify(source.values(), scenario, pairs, seed=seed)
