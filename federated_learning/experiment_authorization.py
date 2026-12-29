"""Closed M11 engineering protocol. No genuine grant exists."""
from collections import Counter
from dataclasses import asdict, dataclass
from hashlib import sha256
from time import monotonic

from .local_training_config import Policy
from .model_artifacts import _canonical
from .partitioning import SITES

COUNTS = {"iid-proxy": (20, 20, 20), "quantity-skew": (30, 18, 12)}
LIMITS = dict(local=18, central=3, federated=18, fits=39, visits=900,
              primary=6, reconstructions=18, aggregates=24, zero=2, successors=6,
              local_scores=6, central_scores=1, federated_scores=6, evaluations=13,
              reserved_test=0)
PROFILE = "heart-minimal-v1"


def require(ok):
    if not ok:
        raise PermissionError("experiment scope denied")


@dataclass(frozen=True, slots=True)
class Step:
    arm: str
    scenario: str
    site: str
    round: int
    action: str
    visits: int = 0
    seed: int = 42
    epoch: int = 1

    def cost(self):
        if self.action == "fit":
            return {self.arm: 1, "fits": 1, "visits": self.visits}
        if self.action == "score":
            return {self.arm + "_scores": 1, "evaluations": 1}
        if self.action == "zero":
            return {"zero": 1}
        return dict(primary=1, reconstructions=3, aggregates=4, successors=1)


def _schedule():
    for number in range(1, 4):
        yield Step("central", "shared", "pool", number, "fit", 60)
    yield Step("central", "shared", "pool", 3, "score")
    for scenario, counts in COUNTS.items():
        for site, n in zip(SITES, counts, strict=True):
            for number in range(1, 4):
                yield Step("local", scenario, site, number, "fit", n)
            yield Step("local", scenario, site, 3, "score")
        yield Step("federated", scenario, "global", 0, "zero")
        for number in range(1, 4):
            for site, n in zip(SITES, counts, strict=True):
                yield Step("federated", scenario, site, number, "fit", n)
            yield Step("federated", scenario, "global", number, "publish")
            yield Step("federated", scenario, "global", number, "score")


STEPS = tuple(_schedule())


@dataclass(frozen=True, slots=True)
class Plan:
    experiment: str = "m11-task02-once"
    population: str = "synthetic"
    profile: str = PROFILE
    seed: int = 42

    def __post_init__(self):
        require(type(self.seed) is int and self.seed == 42 and
                all(type(x) is str for x in (self.experiment, self.population, self.profile))
                and (self.experiment, self.population, self.profile) ==
                ("m11-task02-once", "synthetic", PROFILE))

    def canonical(self):
        self.__post_init__()
        policy = Policy.reference(self.profile)
        return _canonical(dict(
            schema="careledger-m11-plan-v1", **asdict(self), protocol="M11-01",
            protocol_tree="a2d126b9fb6a6aa2ef7b8a9e2ba9805acaec7599",
            dataset="paired-grid-v1", partition="indices-0-59-train-60-71-validation",
            task=policy.task, feature_sha256=policy.feature_sha256, policy=policy.fingerprint,
            sites=SITES, allocation=COUNTS, rounds=3, local_epochs=1,
            arms=["local", "central", "federated"], threshold="0.5", primary="average_precision",
            limits=LIMITS, schedule=[asdict(step) for step in STEPS],
            seconds=900, peak_bytes=2**30, temporary_bytes=10000000,
            retention="spent-marker-and-aggregate-synthetic-report-only"))

    @property
    def fingerprint(self):
        return sha256(self.canonical()).hexdigest()


@dataclass(frozen=True, slots=True)
class Grant:
    plan_id: str
    deadline: float
    _issuer: object


_ISSUER = object()


def _issue(plan, approved_id):
    """Trusted synthetic issuer only, after the external one-shot gate."""
    require(type(plan) is Plan and type(approved_id) is str and approved_id == plan.fingerprint)
    total = Counter()
    for step in STEPS:
        total.update(step.cost())
    require(dict(total) == {k: v for k, v in LIMITS.items() if v})
    return Grant(approved_id, monotonic() + 900, _ISSUER)


def check(plan, grant):
    require(type(plan) is Plan and type(grant) is Grant and grant._issuer is _ISSUER
            and monotonic() < grant.deadline and grant.plan_id == plan.fingerprint)
