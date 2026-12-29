"""Monotone Stage C schedule. Recovery is inspection only."""
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict, replace
from threading import Lock

from ..experiment_authorization import STEPS, require
from ..model_artifacts import _canonical
from ..model_registry import _read
from ..partitioning import SITES
from .plan import CAPS, SCENARIOS, digest
from .storage import Access

NESTED = ("primary", "verify", "manifest", "accept")
_LOCK = Lock()


def schedule(counts, training=216, validation=43, seed=42):
    require(type(seed) is int and seed in (42, 123, 2026))
    require(set(counts) == set(SCENARIOS))
    for row in counts.values():
        require(len(row) == 3 and all(type(n) is int and n > 0 for n in row) and sum(row) == training)
    steps = tuple(replace(s, seed=seed, visits=training if s.arm == "central" else
                          counts[s.scenario][SITES.index(s.site)]) if s.action == "fit"
                  else replace(s, seed=seed) for s in STEPS)
    total = Counter()
    for step in steps:
        total.update(step.cost())
        if step.action == "score":
            total["prediction_visits"] += validation
    require(total == Counter(dict(CAPS, visits=training*15, prediction_visits=validation*13)) and len(steps) == 60)
    return steps


class Journal:
    def __init__(self, access, counts):
        from .batch import SeedAccess
        require(type(access) in (Access, SeedAccess))
        self.policy = access.policy if type(access) is SeedAccess else None
        self.training, self.validation = access.sizes if self.policy else (216, 43)
        self.prefix = access.prefix if self.policy else "m11-"
        access.check()
        self.access = access
        self.steps = schedule(counts, self.training, self.validation,
                              self.policy.experiment_seed if self.policy else 42)
        self.completed_nested = 0
        self.index = self.nested = 0
        self.active = None
        self.state = "ready"
        self.binding = digest(_canonical([asdict(s) for s in self.steps]))
        self.access.save("ledger", self._bytes())

    def _bytes(self):
        remaining = Counter(dict(CAPS, visits=15*self.training, prediction_visits=13*self.validation))
        for s in self.steps[:self.index]:
            remaining.subtract(s.cost())
            if s.action == "score":
                remaining["prediction_visits"] -= self.validation
        body = dict(schema="m11-heart-account-v1", plan=self.access.plan_id,
                    schedule=self.binding, index=self.index, state=self.state,
                    remaining=dict(remaining), nested=self.nested,
                    charges={k: self.nested // 4 + int(i < self.nested % 4)
                             for i, k in enumerate(NESTED)})
        if self.policy:
            body.update(schema="m11-seed-v1", policy=self.policy.fingerprint,
                        attempted=self.index, completed=self.index-int(self.state in ("reserved","failed")),
                        nested_completed=self.completed_nested)
        return _canonical(dict(body, checksum=digest(_canonical(body))))

    def operation(self, step, payload):
        from experiments.comparative_runner import _operation
        op = _operation(step, payload)
        if self.policy:
            op = replace(op, policy=self.policy, session=self.prefix+step.arm+"-"+step.scenario)
        return op

    def verify(self):
        self.access.check()
        require(_read(self.access.root / "ledger") == self._bytes())

    def _persist(self):
        self.access.save("ledger", self._bytes(), replace=True)

    @contextmanager
    def reserve(self, step):
        with _LOCK:
            self.verify()
            require(self.state in ("ready", "complete") and self.index < 60
                    and self.steps[self.index] is step)
            self.index += 1
            self.state = "reserved"
            self._persist()
            ticket = self.active = Ticket(self, step)
        try:
            yield ticket
            self.verify()
            require(ticket.used)
            if step.action == "publish":
                require(ticket.cursor == 4 and (not self.policy or self.completed_nested == self.nested))
        except BaseException:
            self.active = None
            self.verify()
            self.state = "failed"
            self._persist()
            raise
        else:
            self.active = None
            self.state = "complete"
            self._persist()


class Ticket:
    def __init__(self, book, step):
        self.book, self.step = book, step
        self.used, self.cursor = False, 0

    def check(self):
        self.book.verify()
        require(self.book.active is self and self.book.state == "reserved"
                and self.step is self.book.steps[self.book.index-1])

    def claim(self, action, arms):
        with _LOCK:
            self.check()
            require(not self.used and self.step.action == action and self.step.arm in arms)
            self.used = True
            return self.step

    def done(self):
        if self.book.policy:
            self.check()
            require(self.book.completed_nested + 1 == self.book.nested)
            self.book.completed_nested += 1
            self.book._persist()

    def charge(self, name):
        with _LOCK:
            self.check()
            require(not self.book.policy or self.book.completed_nested == self.book.nested)
            require(self.used and self.step.action == "publish" and self.cursor < 4
                    and NESTED[self.cursor] == name and self.book.nested < 24)
            self.cursor += 1
            self.book.nested += 1
            self.book._persist()


class PilotPermit:
    """One live M08 client and operation. Recheck durable reservation at fit."""
    def __init__(self, ticket, client, scope, op):
        from .batch import SeedAccess
        require(type(ticket) is Ticket and type(ticket.book) is Journal
                and type(ticket.book.access) in (Access, SeedAccess))
        self.ticket, self.client, self.scope, self.op = ticket, client, scope, op
        self.completed = self.visits = 0

    def authorize(self, client, scope, operation):
        from ..local_training_config import Policy
        from ..experiment_authorization import PROFILE
        from ..admission import _operation
        _operation(operation)
        self.ticket.check()
        s = self.ticket.step
        require(not self.ticket.used and client is self.client and scope is self.scope
                and scope.population == "verified-training" and scope.count == s.visits
                and operation == self.op and operation.site == s.site
                and operation.scenario == s.scenario and operation.round_number == s.round
                and operation.parent_version == s.round - 1
                and operation.session == self.ticket.book.prefix + s.arm + "-" + s.scenario
                and operation.policy == (self.ticket.book.policy or Policy.reference(PROFILE))
                and s.action == "fit" and s.arm in ("local", "federated"))

    def _reserve(self, operation, n):
        self.authorize(self.client, self.scope, operation)
        require(n == self.ticket.step.visits)
        self.ticket.claim("fit", ("local", "federated"))
