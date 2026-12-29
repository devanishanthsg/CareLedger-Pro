"""Single-session Cleveland provider. No genuine entry without consumed authority."""
from dataclasses import replace
import json
from time import monotonic

import numpy as np
from sklearn.linear_model import SGDClassifier

from experiments.comparative_runner import _operation
from machine_learning.evaluation.binary_metrics import evaluate
from machine_learning.feature_engineering import heart
from machine_learning.models.logistic import epoch_order, probabilities
from machine_learning.models.state import State
from .. import local_training, scoped_dataset as scoped, training_population_allocation as source
from ..experiment_authorization import PROFILE, SITES, require
from ..hospital_client import HospitalClient
from .accounting import PilotPermit
from .storage import Access, DATA


def _extract(session, binding, part):
    require(part in ("training", "validation"))
    training = part == "training"
    spec = heart.MINIMAL
    fields = source.boundaries.SCHEMAS["heart"].candidates if training else spec.inputs
    vectors, labels, patterns = [], [], {}
    for values, label in session.supervised(binding, part, fields):
        if training:
            key = source.grouping.pattern(values)
            require(key not in patterns)
            patterns[key] = len(labels)
        row = dict(zip(fields, values, strict=True))
        vectors.append(heart.transform(spec, {k: row[k] for k in spec.inputs}))
        labels.append(label)
    n, positive = (216, 99) if training else (43, 20)
    require(len(labels) == n and sum(labels) == positive)
    x, y = np.stack(vectors), np.array(labels, np.uint8)
    require(x.shape == (n, 6) and x.dtype == np.float32 and np.isfinite(x).all())
    x.flags.writeable = y.flags.writeable = False
    return x, y


def _allocation(labels, history):
    # The frozen Cleveland study has exactly one record per pattern, verified above.
    groups = tuple(source.engine.Group(f"g{i}", 1-int(y), int(y)) for i, y in enumerate(labels))
    ranges = {}
    for scenario in source.SCENARIOS:
        prior = history["cases"][scenario]["sites"]
        require(type(prior) is list and len(prior) == 3)
        sites, summaries = scoped._membership(groups, scenario, prior)
        for i, site in enumerate(SITES):
            rows = np.flatnonzero(sites == i)
            require(summaries[i].site == site and len(rows) == summaries[i].observations
                    and int(labels[rows].sum()) == summaries[i].positive)
            rows.flags.writeable = False
            ranges[scenario, site] = rows
    return ranges


class HeartProvider:
    spec = heart.MINIMAL

    def __init__(self, access):
        require(type(access) is Access)
        self.access = access
        self.closed = False
        self.started = False
        self.timings = {}

    def prepare(self):
        require(not self.started and not self.closed and not self.access.prepared)
        self.access.prepared = True
        self.started = True
        self.access.check()
        before = monotonic()
        manifest, names = source._metadata()
        prior = json.loads((DATA / "simulation/m07/task03.json").read_bytes())
        require(source.public_status(prior) == prior["protocol"])
        history = prior["studies"]["heart"]
        require(history["contexts"] == names["heart"] and names["heart"][0] == PROFILE)
        session = source.boundaries.VerifiedPartitions(DATA)
        binding = session.binding("heart")
        require(binding.counts == (216, 43, 44) and dict(binding.sources) == manifest["source_sha256"]
                and binding.assignment_sha256 == manifest["studies"]["heart"]["assignment_sha256"])
        self.timings["authentication"] = monotonic() - before
        self.access.check()
        before = monotonic()
        self._train = _extract(session, binding, "training")
        self.access.check()
        self._validation = _extract(session, binding, "validation")
        self.timings["extraction_and_transform"] = monotonic() - before
        self.access.check()
        before = monotonic()
        self._ranges = _allocation(self._train[1], history)
        self.timings["allocation"] = monotonic() - before
        return {s: tuple(len(self._ranges[s, site]) for site in SITES) for s in source.SCENARIOS}

    def reference_identity(self):
        from hashlib import sha256
        require(self.started and not self.closed)
        return tuple(sha256(a.tobytes()).digest() for a in (*self._train, *self._validation))

    def close(self):
        self.closed = True
        self._train = self._validation = self._ranges = None

    def _check(self, ticket):
        require(not self.closed and ticket.book.access is self.access)
        ticket.check()

    def hospital(self, ticket, payload):
        self._check(ticket)
        s = ticket.step
        require(s.arm in ("local", "federated") and s.action == "fit")
        op = ticket.book.operation(s, payload)
        rows = self._ranges[s.scenario, s.site]
        client = HospitalClient(s.site)
        try:
            x, y = self._train
            scope = client._prepare(s.scenario, self.spec, s.visits, x[rows], y[rows],
                                    population="verified-training")
            permit = PilotPermit(ticket, client, scope, op)
            result = local_training.train_local(client, scope, payload, replace(op), trusted=op,
                                                budget=permit, deadline=self.access.start+1800)
            require(permit.completed == 1 and permit.visits == result.visits == s.visits)
            return result
        finally:
            client.close()

    def central(self, ticket, parent):
        self._check(ticket)
        s = ticket.claim("fit", ("central",))
        x, y = self._train
        require(s.scenario == "shared" and len(y) == s.visits == ticket.book.training)
        order = epoch_order(parent.config, s.round - 1, len(y))
        model = SGDClassifier(**parent.config.settings())
        w, b = parent.extract()
        self._check(ticket)
        model.fit(x[order].astype(np.float64), y[order], coef_init=w, intercept_init=b)
        require(model.n_iter_ == 1 and model.t_ == len(y)+1 and np.array_equal(model.classes_, [0, 1]))
        return State(self.spec, parent.config, model.coef_, model.intercept_)

    def score(self, ticket, state, *, partition="validation"):
        require(partition == "validation")
        self._check(ticket)
        ticket.claim("score", ("central", "local", "federated"))
        x, y = self._validation
        require(len(y) == ticket.book.validation)
        return evaluate(y, probabilities(self.spec, state, x)[:, 1], 0.5)
