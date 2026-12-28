"""Trusted local M07 operation. Only aggregate results leave the operation."""
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

from machine_learning.feature_engineering import diabetes, heart, readmission
from machine_learning.feature_engineering.compatibility import digest
from machine_learning.preprocessing import boundaries, grouping, partitioning
from . import partitioning as engine

CONTEXTS = {
    "diabetes": ((diabetes.EXPANDED, 20),),
    "heart": ((heart.MINIMAL, 6), (heart.EXPANDED, 18)),
    "readmission": ((readmission.MINIMAL, 13), (readmission.EXPANDED, 25)),
}
SCENARIOS = ("iid-proxy", "quantity-skew")


def require(ok):
    if not ok:
        raise ValueError("training population verification failed")


def _metadata():
    frozen = partitioning.FROZEN.read_bytes()
    registry = (Path(__file__).resolve().parents[1] / "docs/m03/feature-registry.json").read_bytes()
    require(sha256(frozen).hexdigest() ==
            "a3a783a92fb94e72c8bd1af98f1153cdba263d24767765cfcda15f6cd53ddd0a")
    require(sha256(registry).hexdigest() ==
            "90ae301a67ac0629318377ba37f8d18c34ffff2c1a43a9f27e6ca716978016e7")
    manifest = json.loads(frozen)
    require((manifest["eligibility"], manifest["version"], manifest["seed"]) ==
            ("M02-04.1", "M02-05.1", 42))
    specs = {item["sha256"]: item for item in json.loads(registry)}
    names = {}
    for task, contexts in CONTEXTS.items():
        names[task] = []
        for spec, width in contexts:
            item = specs[digest(spec)]
            require(item["task"] == spec.task == task and item["dimension"] == spec.dimension == width)
            require(item["eligibility"] == manifest["eligibility"]
                    and item["partition"] == manifest["version"]
                    and tuple(item["inputs"]) == spec.inputs)
            names[task].append(item["id"])
    return manifest, names


def _collect(session, task, expected, *, partition="training"):
    require(partition == "training" and task in CONTEXTS)
    binding = session.binding(task)
    require(binding.study == task and binding.counts[0] == expected["records"])
    buckets = {}

    def count(key, label):
        require(type(label) is int and label in (0, 1))
        buckets.setdefault(key, [0, 0])[label] += 1

    if task == "readmission":
        with session.grouped_training(binding, readmission.EXPANDED.inputs) as rows:
            for _, label, token in rows:
                require(type(token) is int and token >= 0)
                count(token, label)
    else:
        inputs = boundaries.SCHEMAS[task].candidates
        require(inputs == tuple(item[0] for item in binding.features))
        for predictors, label in session.supervised(binding, partition, inputs):
            require(len(predictors) == len(inputs))
            count(grouping.pattern(predictors), label)

    # Insertion order captures first occurrence. No lookup keys enter the engine.
    groups = tuple(engine.Group(f"g{i}", n, p) for i, (n, p) in enumerate(buckets.values()))
    require(len(groups) == expected["groups"])
    for name, field in (("negative", "negative"), ("positive", "positive"), ("total", "records")):
        require(sum(getattr(g, name) for g in groups) == expected[field])
    return groups


def _audit(groups, scenario, result):
    checked = engine.verify(groups, scenario, result.membership)
    require(checked == result)
    assigned = dict(result.membership)
    require(len(assigned) == len(result.membership) == len(groups))
    totals = {s: Counter() for s in engine.SITES}
    for g in groups:
        totals[assigned[g.key]].update(groups=1, observations=g.total,
                                       negative=g.negative, positive=g.positive)
    size = sum(g.total for g in groups)
    rate = Fraction(sum(g.positive for g in groups), size)
    for row, weight in zip(result.summaries, engine.targets(scenario, 7101), strict=True):
        require(all(getattr(row, k) == v for k, v in totals[row.site].items()))
        require(min(row.negative, row.positive) > 0)
        require(abs(Fraction(row.observations, size) - Fraction(weight, 30)) <= Fraction(2, 100))
        require(abs(Fraction(row.positive, row.observations) - rate) <= Fraction(3, 100))


def _scenario(groups, scenario):
    result = engine.allocate(groups, scenario, seed=7101)
    _audit(groups, scenario, result)
    # Private bytes and digest are compared only in memory, never returned.
    replay = engine.authenticate(reversed(groups), scenario, result.private, result.fingerprint)
    require(replay == result)
    return [dict(asdict(row), both_classes=True, accepted=True) for row in result.summaries]


def _measure(operation, *args):
    wall, cpu = perf_counter(), process_time()
    value = operation(*args)
    return value, dict(wall_seconds=perf_counter()-wall, cpu_seconds=process_time()-cpu)


def run(root, *, approved=False):
    """Operator opt-in, not an authentication mechanism. No generic partition selector."""
    if approved is not True:
        raise PermissionError("explicit Task 03 authorization required")
    manifest, names = _metadata()
    session, timing = _measure(boundaries.VerifiedPartitions, root)
    evidence = dict(authentication=timing, studies={})
    for task in CONTEXTS:
        binding = session.binding(task)
        study = manifest["studies"][task]
        require(binding.assignment_sha256 == study["assignment_sha256"]
                and dict(binding.sources) == manifest["source_sha256"])
        groups, elapsed = _measure(_collect, session, task, study["partitions"]["training"])
        cases = {}
        for scenario in SCENARIOS:
            sites, duration = _measure(_scenario, groups, scenario)
            cases[scenario] = dict(sites=sites, allocation_and_replay=duration)
        evidence["studies"][task] = dict(contexts=names[task], extraction=elapsed, cases=cases)
        del groups
    return evidence


def public_status(evidence):
    """Allowlist only. No copying of private fields or arbitrary keys."""
    require(set(evidence["studies"]) == set(CONTEXTS))
    for task in CONTEXTS:
        for scenario in SCENARIOS:
            rows = evidence["studies"][task]["cases"][scenario]["sites"]
            require(tuple(r["site"] for r in rows) == engine.SITES
                    and all(r["accepted"] is True for r in rows))
    return dict(algorithm="whole-group-sha256", version=engine.VERSION, seed=7101,
                scenarios=list(SCENARIOS), verified=6, conservation=True,
                in_memory_replay=True, evidence="restricted aggregates")
