"""Trusted sequential preparation, never a coordinator or client data loader."""
from dataclasses import asdict
import json
from pathlib import Path

import numpy as np

from . import training_population_allocation as source
from .hospital_client import HospitalClient
from .training_population_allocation import engine, require

_MODULES = {"diabetes": source.diabetes, "heart": source.heart, "readmission": source.readmission}


def _buffers(session, task, expected):
    """Keep row alignment inside the same authenticated operation as grouping."""
    binding = session.binding(task)
    size = expected["records"]
    require(binding.study == task and binding.counts[0] == size)
    contexts = source.CONTEXTS[task]
    expanded = contexts[-1][0]
    matrix = np.empty((size, expanded.dimension), np.float32)
    labels = np.empty(size, np.uint8)
    indices = np.empty(size, np.int32)
    buckets = {}
    counts = []
    used = 0

    def append(values, label, key):
        nonlocal used
        require(used < size and type(label) is int and label in (0, 1))
        ordinal = buckets.setdefault(key, len(buckets))
        if ordinal == len(counts):
            counts.append([0, 0])
        counts[ordinal][label] += 1
        selected = dict(zip(inputs, values, strict=True))
        transform = _MODULES[task].transform
        vector = transform(expanded, {k: selected[k] for k in expanded.inputs})
        require(vector.dtype == np.float32 and vector.shape == (expanded.dimension,))
        if len(contexts) == 2:
            minimal, width = contexts[0]
            small = transform(minimal, {k: selected[k] for k in minimal.inputs})
            require(small.dtype == np.float32 and np.array_equal(small, vector[:width]))
        matrix[used], labels[used], indices[used] = vector, label, ordinal
        used += 1

    if task == "readmission":
        inputs = expanded.inputs
        with session.grouped_training(binding, inputs) as rows:
            for values, label, token in rows:
                require(type(token) is int and token >= 0)
                append(values, label, token)
    else:
        inputs = source.boundaries.SCHEMAS[task].candidates
        require(inputs == tuple(field[0] for field in binding.features))
        for values, label in session.supervised(binding, "training", inputs):
            append(values, label, source.grouping.pattern(values))

    require(used == size and len(counts) == expected["groups"])
    require(int(labels.sum()) == expected["positive"] == size - expected["negative"])
    groups = tuple(engine.Group(f"g{i}", n, p) for i, (n, p) in enumerate(counts))
    return matrix, labels, indices, groups


def _membership(groups, scenario, prior):
    result = engine.allocate(groups, scenario, seed=7101)
    source._audit(groups, scenario, result)
    require(engine.authenticate(reversed(groups), scenario, result.private,
                                result.fingerprint) == result)
    if prior is not None:
        actual = [dict(asdict(r), accepted=True, both_classes=True) for r in result.summaries]
        require(json.dumps(actual, sort_keys=True, default=str) == json.dumps(prior, sort_keys=True))
    lookup = dict(result.membership)
    sites = np.fromiter((engine.SITES.index(lookup[g.key]) for g in groups), dtype=np.uint8)
    return sites, result.summaries


def _visit(task, scenario, buffers, membership, operation, population):
    matrix, labels, indices, groups = buffers
    sites, summaries = membership
    require(len(sites) == len(groups) and np.all(sites < len(engine.SITES)))
    assigned = sites[indices]
    verified = 0
    for i, summary in enumerate(summaries):
        rows = np.flatnonzero(assigned == i)
        require(summary.site == engine.SITES[i] and rows.size == summary.observations
                and int(labels[rows].sum()) == summary.positive)
        for spec, width in source.CONTEXTS[task]:
            client = HospitalClient(summary.site)
            try:
                scope = client._prepare(scenario, spec, summary.observations,
                                        matrix[rows, :width], labels[rows], population=population)
                x, y = client.dataset(scope)
                require(np.array_equal(x, matrix[rows, :width]) and np.array_equal(y, labels[rows]))
                del x, y
                operation(client, scope)
                verified += 1
            finally:
                client.close()
    return verified


def _check(client, scope):
    require(client.metadata()["state"] == "ready" and scope.count > 0)


def _task(session, task, expected, prior):
    buffers, prep = source._measure(_buffers, session, task, expected)
    cases = {}
    for scenario in source.SCENARIOS:
        membership, reconstruction = source._measure(
            _membership, buffers[-1], scenario, prior["cases"][scenario]["sites"])
        count, verification = source._measure(
            _visit, task, scenario, buffers, membership, _check, "verified-training")
        require(count == 3 * len(source.CONTEXTS[task]))
        cases[scenario] = dict(verified=count, reconstruction=reconstruction, checks=verification)
        del membership
    return dict(preparation=prep, scenarios=cases)


def verify_training(*, approved=False):
    """Restricted operator entry point. Never accept an external path or callback."""
    if approved is not True:
        raise PermissionError("separate Task 04 authorization required")
    root = Path(r"D:\CareLedger-Pro-data")
    prior = json.loads((root / "simulation/m07/task03.json").read_bytes())
    require(source.public_status(prior) == prior["protocol"])
    manifest, names = source._metadata()
    session, authentication = source._measure(source.boundaries.VerifiedPartitions, root)
    report = {}
    for task in source.CONTEXTS:
        study = manifest["studies"][task]
        binding = session.binding(task)
        require(dict(binding.sources) == manifest["source_sha256"]
                and binding.assignment_sha256 == study["assignment_sha256"]
                and prior["studies"][task]["contexts"] == names[task])
        report[task] = _task(session, task, study["partitions"]["training"], prior["studies"][task])
    return dict(authentication=authentication, studies=report)
