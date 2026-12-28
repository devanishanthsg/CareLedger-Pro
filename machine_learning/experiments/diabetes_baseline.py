"""Fixed M04 Task 03 budget. No testing partition or model export option."""
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import platform
from statistics import mean, stdev
from time import perf_counter

import numpy as np
import pandas
import sklearn
from sklearn.dummy import DummyClassifier
from threadpoolctl import threadpool_limits

from machine_learning.evaluation.binary_metrics import evaluate
from machine_learning.feature_engineering import diabetes
from machine_learning.models.config import Config
from machine_learning.models.logistic import probabilities, train
from machine_learning.models.serialization import dumps
from machine_learning.models.state import State, identity
from machine_learning.preprocessing.boundaries import VerifiedPartitions


SEEDS = (42, 123, 2026)
PARTS = ("training", "validation")
DOCS = Path(__file__).resolve().parents[2] / "docs"
SOURCE = "a971809d0786d2d7d7f6070f83dfe8af9d860ea33a79e0e2701c8a49f78f9861"
BASE = "8f37c08035a1a6147bb3cfa552e361a3ba75f0cb"


def check(ok):
    if not ok:
        raise ValueError("Baseline experiment integrity check failed")


def features(session, spec, part, counts):
    check(part in PARTS)
    identity(spec)
    size = sum(counts)
    x = np.empty((size, spec.dimension), dtype=np.float32)
    y = np.empty(size, dtype=np.int64)
    stream = diabetes.supervised(session, spec, part)
    for i, (row, label) in zip(range(size), stream, strict=True):
        check(row.shape == (spec.dimension,) and row.dtype == x.dtype and
              np.isfinite(row).all() and label in (0, 1))
        x[i], y[i] = row, label
    check(np.bincount(y, minlength=2).tolist() == list(counts))
    return x, y


def experiment(spec, training, validation, strategy=None, seed=None):
    x, y = training
    vx, vy = validation
    meta = identity(spec)
    check((strategy in ("most_frequent", "prior") and seed is None) or
          (strategy is None and seed in SEEDS))
    counts = np.bincount(y, minlength=2)
    prior = counts / len(y)
    item = dict(id=meta["feature_id"] + "-" + (strategy or str(seed)),
                feature_id=meta["feature_id"], feature_sha256=meta["feature_sha256"],
                strategy=strategy, seed=seed, training=len(y), validation=len(vy),
                training_counts=counts.tolist(), training_prior=prior.tolist(),
                validation_counts=np.bincount(vy, minlength=2).tolist(),
                parameter_bytes=None, serialized_bytes=None, state_sha256=None)
    start = perf_counter()
    if strategy:
        model = DummyClassifier(strategy=strategy).fit(x, y)
        fitted = perf_counter()
        check(np.array_equal(model.classes_, [0, 1]) and np.array_equal(model.class_prior_, prior))
        item.update(family="DummyClassifier", config=dict(strategy=strategy))
    else:
        config = Config(seed=seed)
        state = train(spec, State.zero(spec, config), x, y)
        fitted = perf_counter()
        payload = dumps(state)
        item.update(family="SGDClassifier", config=asdict(config) | config.settings(),
                    parameter_bytes=sum(a.nbytes for a in state.extract()),
                    serialized_bytes=len(payload), state_sha256=sha256(payload).hexdigest())
    tick = perf_counter()
    prob = model.predict_proba(vx) if strategy else probabilities(spec, state, vx)
    inferred = perf_counter()
    check(prob.shape == (len(vy), 2) and np.isfinite(prob).all() and
          np.allclose(prob.sum(axis=1), 1.0, rtol=0, atol=1e-15))
    if strategy:
        check(np.all(prob == prob[0]))
        item["constant_probabilities"] = prob[0].tolist()
    item.update(evaluate(vy, prob[:, 1], threshold=0.5))
    check(item["metrics"]["average_precision"] is not None)
    item["seconds"] = dict(training=fitted - start, inference=inferred - tick,
                           evaluation=perf_counter() - inferred)
    return item


def summarize(runs):
    check(tuple(row["seed"] for row in runs) == SEEDS)
    summary = {}
    for key in runs[0]["metrics"]:
        values = [r["metrics"][key] for r in runs]
        if None in values:
            summary[key] = dict(mean=None, sample_sd=None, minimum=None, maximum=None,
                                reason="undefined in at least one seed")
        else:
            summary[key] = dict(mean=mean(values), sample_sd=stdev(values),
                                minimum=min(values), maximum=max(values))
    return summary


def condition(session, spec, counts):
    start = perf_counter()
    training = features(session, spec, "training", counts["training"])
    mid = perf_counter()
    validation = features(session, spec, "validation", counts["validation"])
    times = dict(training=mid - start, validation=perf_counter() - mid)
    runs = [experiment(spec, training, validation, strategy=s) for s in ("most_frequent", "prior")]
    logistic = [experiment(spec, training, validation, seed=s) for s in SEEDS]
    return dict(feature=identity(spec), extraction_seconds=times, runs=runs + logistic,
                seed_summary=summarize(logistic))


def run(root):
    start = perf_counter()
    plan = json.loads((DOCS / "m04/model-training-plan.json").read_bytes())["frozen"]
    manifest = (DOCS / "m02/partition-manifest.json").read_bytes()
    check(sha256(manifest).hexdigest().upper() == plan["manifest_sha256"])
    check(json.loads(manifest)["seed"] == plan["split_seed"] == 42)
    specs = (diabetes.MINIMAL, diabetes.EXPANDED)
    for spec, ref in zip(specs, plan["specifications"], strict=True):
        meta = identity(spec)
        check(meta["feature_id"] == ref["id"] and meta["feature_sha256"] == ref["sha256"])
    tick = perf_counter()
    session = VerifiedPartitions(root)
    initialization = perf_counter() - tick
    binding = session.binding("diabetes")
    check(binding.assignment_sha256 == plan["assignment_sha256"] and
          binding.eligibility == plan["eligibility"] and binding.split == plan["partition"])
    check(dict(binding.sources)["diabetes"] == SOURCE)
    counts = {k: [plan["counts"][k][c] for c in ("negative", "positive")] for k in PARTS}
    check(counts == {"training": [152645, 25246], "validation": [30529, 5050]})
    with threadpool_limits(limits=1):
        conditions = [condition(session, spec, counts) for spec in specs]
    runs = [row for c in conditions for row in c["runs"]]
    check(len({row["id"] for row in runs}) == len(runs) == 10)
    check(sum(row["config"].get("epochs", 0) for row in runs) == 60)
    return dict(task="M04-03", engine_base=BASE, runner_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                metrics_sha256=sha256(Path(evaluate.__code__.co_filename).read_bytes()).hexdigest(),
                environment=dict(python=platform.python_version(), numpy=np.__version__,
                                 pandas=pandas.__version__, sklearn=sklearn.__version__),
                source_sha256=SOURCE, assignment_sha256=binding.assignment_sha256,
                manifest_sha256=plan["manifest_sha256"], split_seed=42, partition=binding.split,
                eligibility=binding.eligibility, partitions=PARTS, classes=[0, 1], threshold=0.5,
                shuffle="PCG64 SeedSequence([seed, 0, 0, epoch])", threads=1,
                initialization="fresh zeros", session_seconds=initialization,
                conditions=conditions, total_seconds=perf_counter() - start)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    print(json.dumps(run(parser.parse_args().root), indent=2, allow_nan=False))
