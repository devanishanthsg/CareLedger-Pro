"""One disease, two bounded projections. No authenticated cache survives close."""
from collections import Counter
from contextlib import nullcontext
import json
import numpy as np

from machine_learning.preprocessing.ingestion import observer, observe_access
from ..experiment_authorization import SITES, require
from ..local_training_config import carrier
from .matrix import SIZES, SCENARIOS, access_limits
from .provider import HeartProvider, source, scoped, DATA


def immutable(a):
    return np.frombuffer(a.tobytes(), dtype=a.dtype).reshape(a.shape)


def extract(session, binding, spec, part, expected):
    require(part in ("training", "validation") and spec == source.CONTEXTS[binding.study][0][0])
    training = part == "training"
    patients = training and binding.study == "readmission"
    fields = (source.boundaries.SCHEMAS[binding.study].candidates
              if training and not patients else spec.inputs)
    stream = (session.grouped_training(binding, fields) if patients else
              nullcontext(session.supervised(binding, part, fields)))
    n = expected["records"]
    x = np.empty((n, spec.dimension), np.float32)
    y = np.empty(n, np.uint8)
    index = np.empty(n, np.int32) if training else None
    groups, counts = {}, []
    transform = scoped._MODULES[spec.task].transform
    used = 0
    with stream as rows:
        for row in rows:
            values, label = row[:2]
            require(used < n and type(label) is int and label in (0, 1))
            if training:
                key = row[2] if patients else source.grouping.pattern(values)
                if patients:
                    require(type(key) is int and key >= 0)
                i = groups.setdefault(key, len(groups))
                if i == len(counts):
                    counts.append([0, 0])
                counts[i][label] += 1
                index[used] = i
            selected = dict(zip(fields, values, strict=True))
            observe_access("transform")
            vector = transform(spec, {k: selected[k] for k in spec.inputs})
            require(vector.dtype == np.float32 and vector.shape == (spec.dimension,))
            x[used], y[used] = vector, label
            used += 1
    require(used == n and int(y.sum()) == expected["positive"] and np.isfinite(x).all())
    if training:
        require(len(counts) == expected["groups"])
        for label in (0, 1):
            require(np.array_equal(np.bincount(index[y == label], minlength=len(counts)),
                                   [c[label] for c in counts]))
    return (immutable(x), immutable(y)), index, tuple(
        source.engine.Group(f"g{i}", a, b) for i, (a, b) in enumerate(counts))


def allocate(groups, index, labels, history):
    ranges = {}
    for scenario in SCENARIOS:
        prior = history["cases"][scenario]["sites"]
        require(type(prior) is list and len(prior) == 3)
        observe_access("allocate")
        membership, summaries = scoped._membership(groups, scenario, prior)
        observe_access("recheck")
        sites = membership[index]
        for i, site in enumerate(SITES):
            rows = np.flatnonzero(sites == i)
            require(summaries[i].site == site and len(rows) == summaries[i].observations
                    and int(labels[rows].sum()) == summaries[i].positive)
            ranges[scenario, site] = immutable(rows)
        require(sum(len(ranges[scenario, h]) for h in SITES) == len(labels))
    return ranges


class Context(HeartProvider):
    def __init__(self, parent):
        self.parent = parent
        self.access = None
        self.started = self.closed = False
        self.events = Counter()
        self.spec = source.CONTEXTS[parent.task][0][0]

    def prepare(self):
        from .batch import Batch
        require(type(self.parent) is Batch and not self.started and not self.closed)
        self.parent.check("preparing")
        self.started = True
        task = self.parent.task
        limits = access_limits(task)

        def count(key):
            require(key in limits and self.events[key] < limits[key])
            self.events[key] += 1

        token = observer.set(count)
        try:
            frozen, names = source._metadata()
            study = frozen["studies"][task]
            count("history")
            prior = json.loads((DATA/"simulation/m07/task03.json").read_bytes())
            require(source.public_status(prior) == prior["protocol"])
            history = prior["studies"][task]
            require(history["contexts"] == names[task])
            session = source.boundaries.VerifiedPartitions(DATA)
            binding = session.binding(task)
            require(binding.counts == SIZES[task][:3] and binding.study == task and
                    dict(binding.sources) == frozen["source_sha256"] and
                    binding.assignment_sha256 == study["assignment_sha256"])
            self.parent.check("preparing")
            parts = study["partitions"]
            self._train, index, groups = extract(session, binding, self.spec, "training", parts["training"])
            require(len(groups) == SIZES[task][3])
            self._validation, _, _ = extract(session, binding, self.spec, "validation", parts["validation"])
            self._ranges = allocate(groups, index, self._train[1], history)
            require(self.events == Counter(limits))
            return {s: tuple(len(self._ranges[s, h]) for h in SITES) for s in SCENARIOS}
        finally:
            observer.reset(token)

    def _check(self, ticket):
        require(self.access is not None and self.access.parent is self.parent
                and ticket.book.policy == self.access.policy and ticket.step.seed == self.access.seed)
        super()._check(ticket)

    def hospital(self, ticket, payload):
        self._check(ticket)
        require(len(self._ranges[ticket.step.scenario, ticket.step.site]) == ticket.step.visits)
        return super().hospital(ticket, payload)

    def central(self, ticket, parent):
        require((parent.spec, parent.config) == carrier(self.access.policy))
        return super().central(ticket, parent)

    def score(self, ticket, state, *, partition="validation"):
        require(partition == "validation" and (state.spec, state.config) == carrier(self.access.policy))
        return super().score(ticket, state, partition=partition)
