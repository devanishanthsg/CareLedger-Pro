"""Sequential scoped local SGD. No dataset loader or public transport."""
from dataclasses import dataclass, field
from math import isfinite
from time import monotonic

import numpy as np
from sklearn.linear_model import SGDClassifier
from threadpoolctl import threadpool_limits

from machine_learning.models import serialization as wire
from machine_learning.models.config import require
from machine_learning.models.state import State
from .global_state import restore
from .hospital_client import HospitalClient, Scope, _validate
from .local_training_config import carrier
from .training_identity import Operation, derive_seed


class Budget:
    """Trusted sequential driver owns one ledger for the whole matrix."""
    def __init__(self):
        self.attempts = self.reserved = self.completed = self.visits = 0
        self._uses = {}

    def _reserve(self, op, n):
        key = (op.policy.feature, op.scenario, op.site)
        uses = self._uses.get(key, 0)
        if uses >= 2 or self.attempts >= 60 or self.reserved + n > 1200:
            raise RuntimeError("synthetic budget exhausted")
        self._uses[key] = uses + 1
        self.attempts += 1
        self.reserved += n


@dataclass(frozen=True, slots=True)
class Result:
    operation: Operation
    state: State = field(repr=False)
    update_sha256: str
    observations: int
    elapsed_seconds: float

    @property
    def epochs(self):
        return self.operation.policy.local_epochs

    @property
    def visits(self):
        return self.observations * self.epochs


def _guard(deadline, cancelled):
    if cancelled is not None and cancelled.is_set():
        raise InterruptedError("local operation cancelled")
    if monotonic() >= deadline:
        raise TimeoutError("local deadline exceeded")


def _scope(client, scope, op, width):
    _context(client, scope, op, width)
    require(scope.population == "synthetic" and 0 < scope.count <= 60)


def _context(client, scope, op, width):
    require(type(client) is HospitalClient and type(scope) is Scope and client.state == "ready")
    policy = op.policy
    require(scope.site == op.site and scope.scenario == op.scenario)
    require((scope.task, scope.feature, scope.revision, scope.feature_sha256, scope.width) ==
            (policy.task, policy.feature, policy.revision, policy.feature_sha256, width))
    require(scope.eligibility == "M02-04.1" and scope.split == "M02-05.1")
    require(type(scope.count) is int)
    require(client.metadata() == dict(site=op.site, state="ready", task=policy.task,
                                      feature=policy.feature, revision=policy.revision,
                                      scenario=op.scenario))


def train_local(client, scope, payload, operation, *, trusted, budget, synthetic=False,
                deadline=None, cancelled=None):
    """Return a validated complete update or raise. The issuer owns client closure."""
    start = monotonic()
    if synthetic is True:
        require(type(budget) is Budget)
    else:
        from .heart_smoke import _Permit
        if type(budget) is not _Permit:
            from .experiments.accounting import PilotPermit
            if type(budget) is not PilotPermit:
                raise PermissionError("local authorization required")
        if synthetic is not False:
            raise PermissionError("local authorization required")
    require(type(operation) is Operation and type(trusted) is Operation)
    require(operation == trusted)
    if deadline is None:
        deadline = start + 900
    require(type(deadline) in (int, float) and isfinite(deadline))
    deadline = min(deadline, start + 900)
    _guard(deadline, cancelled)
    policy = trusted.policy
    spec, config = carrier(policy)
    if synthetic:
        _scope(client, scope, trusted, spec.dimension)
    else:
        _context(client, scope, trusted, spec.dimension)
        budget.authorize(client, scope, trusted)
    parent = restore(payload, operation, trusted=trusted)
    x, y = client.dataset(scope, partition="training")
    n = scope.count
    _validate(x, y, spec.dimension, n)
    order = np.random.Generator(np.random.PCG64(derive_seed(trusted, "order", 0))).permutation(n)
    settings = config.settings()
    settings.update(eta0=policy.eta0, alpha=policy.alpha, max_iter=policy.local_epochs,
                    random_state=derive_seed(trusted, "estimator", 0))
    model = SGDClassifier(**settings)
    w, b = parent.extract()
    features, labels = x[order].astype(np.float64, order="C"), y[order]
    with threadpool_limits(limits=1):
        _guard(deadline, cancelled)
        budget._reserve(trusted, n)
        _guard(deadline, cancelled)
        try:
            model.fit(features, labels, coef_init=w, intercept_init=b)
        except Exception:
            raise RuntimeError("local optimizer failed") from None
    require(model.n_iter_ == 1 and model.t_ == n + 1 and np.array_equal(model.classes_, [0, 1]))
    budget.completed += 1
    budget.visits += n
    _guard(deadline, cancelled)
    update = State(spec, config, model.coef_, model.intercept_)
    data = wire.dumps(update)
    checked = wire.loads(data, spec)
    checked.check(spec)
    require(checked.config == config and wire.dumps(checked) == data)
    require(wire.dumps(parent) == payload and wire.fingerprint(parent) == trusted.parent_sha256)
    client.dataset(scope)
    result = Result(trusted, checked, wire.fingerprint(checked), n, monotonic() - start)
    _guard(deadline, cancelled)
    return result
