"""Bounded validation study. Invoke explicitly with the external data root."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import platform
from time import perf_counter

import numpy as np
import pandas
import sklearn
from threadpoolctl import threadpool_limits

from machine_learning.experiments import diabetes_baseline as base
from machine_learning.experiments.diabetes_baseline import (
    Config, SEEDS, State, check, diabetes, dumps, evaluate, features, identity, summarize)
from machine_learning.models import logistic

GRID = dict(A=(.001, .0001), B=(.001, .001), C=(.01, .0001), D=(.01, .001))
SPECS = (diabetes.MINIMAL, diabetes.EXPANDED)
COUNTS = dict(training=[152645, 25246], validation=[30529, 5050])
PARENT = "f9b40269f4eca49c358d9cc8eef1d8bf5e4f481f"
EVIDENCE = "f7de29c31287d951452a62ac1d27d30c831ed197dc7263934bdaddfb8effe6aa"
ARTIFACT_SEED = 42


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def config(key, seed):
    rate, alpha = GRID[key]
    return Config(seed=seed, eta0=rate, alpha=alpha)


def settings(cfg):
    return asdict(cfg) | cfg.settings()


def prior():
    path = base.DOCS / "m04/baseline-experiment-results.json"
    check(digest(path) == EVIDENCE)
    old = json.loads(path.read_bytes())
    check(old["runner_sha256"] == digest(base.__file__) and
          old["metrics_sha256"] == digest(evaluate.__code__.co_filename))
    check(old["environment"] == dict(python=platform.python_version(), numpy=np.__version__,
                                     pandas=pandas.__version__, sklearn=sklearn.__version__))
    check(old["manifest_sha256"].lower() == digest(base.DOCS / "m02/partition-manifest.json"))
    check(old["source_sha256"] == base.SOURCE and old["split_seed"] == 42 and
          old["classes"] == [0, 1] and old["threshold"] == .5 and
          old["partitions"] == list(base.PARTS))
    for spec, condition in zip(SPECS, old["conditions"], strict=True):
        check(condition["feature"] == identity(spec))
        rows = condition["runs"][2:]
        check(condition["seed_summary"] == summarize(rows))
        for row in rows:
            check(row["config"] == settings(config("A", row["seed"])))
    return old


def aggregate(rows, meta):
    check(len(rows) == 12)
    groups = []
    for key, (rate, alpha) in GRID.items():
        ordered = []
        for seed in SEEDS:
            matches = [r for r in rows if r["grid"] == key and r["seed"] == seed]
            check(len(matches) == 1)
            r = matches[0]
            check(r["feature_sha256"] == meta["feature_sha256"] and
                  r["feature_id"] == meta["feature_id"] and r["weights"] is None and
                  r["config"] == settings(config(key, seed)) and
                  r["training_counts"] == COUNTS["training"] and
                  r["validation_counts"] == COUNTS["validation"] and
                  list(map(sum, r["confusion"])) == COUNTS["validation"])
            check(0 <= r["metrics"]["average_precision"] <= 1)
            ordered.append(r)
        groups.append(dict(feature_id=meta["feature_id"], dimension=meta["dimension"],
                           grid=key, eta0=rate, alpha=alpha, stats=summarize(ordered)))
    return groups


def best(groups):
    return min(groups, key=lambda g: (-g["stats"]["average_precision"]["mean"],
                                      g["dimension"], g["eta0"], g["alpha"]))


def compare(primary, weighted):
    check(primary["config"] == weighted["config"] and primary["weights"] is None
          and weighted["weights"] is not None and
          primary["feature_sha256"] == weighted["feature_sha256"])
    delta = {}
    for k, v in primary["metrics"].items():
        w = weighted["metrics"][k]
        delta[k] = None if None in (w, v) else w - v
    for name, i, j in (("fp", 0, 1), ("fn", 1, 0)):
        delta[name] = weighted["confusion"][i][j] - primary["confusion"][i][j]
    return delta


def fit(spec, training, validation, key, seed, weighted=False):
    x, y = training
    vx, vy = validation
    cfg = config(key, seed)
    weights = logistic.balanced_weights(y) if weighted else None
    samples = weights[y] if weighted else None
    start = perf_counter()
    state = logistic.train(spec, State.zero(spec, cfg), x, y, sample_weight=samples)
    elapsed = perf_counter() - start
    payload = dumps(state)
    check(len(payload) <= 16384)
    tick = perf_counter()
    p = logistic.probabilities(spec, state, vx)[:, 1]
    inferred = perf_counter()
    scores = evaluate(vy, p, .5)
    check(list(map(sum, scores["confusion"])) == np.bincount(vy).tolist())
    # Equal-width reliability bins, last right endpoint included.
    bins = np.searchsorted(np.arange(1, 10) / 10, p, side="right")
    reliability = []
    for i in range(10):
        mask = bins == i
        count = int(mask.sum())
        reliability.append([count, float(p[mask].mean()) if count else None,
                            float(vy[mask].mean()) if count else None])
    seconds = dict(training=elapsed, inference=inferred - tick, evaluation=perf_counter() - inferred)
    meta = identity(spec)
    name = f"{meta['feature_id']}-{key}-{seed}" + ("-balanced" if weighted else "")
    return dict(id=name, family="SGDClassifier", feature_id=meta["feature_id"],
                feature_sha256=meta["feature_sha256"], grid=key, seed=seed, config=settings(cfg),
                weights=weights.tolist() if weighted else None, training=len(y), validation=len(vy),
                training_counts=np.bincount(y).tolist(), validation_counts=np.bincount(vy).tolist(),
                parameter_bytes=sum(a.nbytes for a in state.extract()), serialized_bytes=len(payload),
                state_sha256=sha256(payload).hexdigest(), seconds=seconds, reliability=reliability,
                **scores)


def condition(session, spec, previous):
    start = perf_counter()
    train = features(session, spec, "training", COUNTS["training"])
    mid = perf_counter()
    valid = features(session, spec, "validation", COUNTS["validation"])
    times = [mid - start, perf_counter() - mid]
    rows = [r | dict(grid="A", weights=None) for r in previous["runs"][2:]]
    rows.extend(fit(spec, train, valid, k, s) for k in GRID if k != "A" for s in SEEDS)
    groups = aggregate(rows, identity(spec))
    key = best(groups)["grid"]
    paired = []
    for r in rows:
        if r["grid"] == key:
            w = fit(spec, train, valid, key, r["seed"], True)
            paired.append(w | dict(delta=compare(r, w)))
    return dict(feature=identity(spec), extraction_seconds=times, primary=rows, groups=groups,
                selected=key, sensitivity=paired, weighted_stats=summarize(paired))


def run(root):
    start = perf_counter()
    old = prior()
    tick = perf_counter()
    session = base.VerifiedPartitions(root)
    init = perf_counter() - tick
    binding = session.binding("diabetes")
    check(binding.assignment_sha256 == old["assignment_sha256"] and
          binding.eligibility == old["eligibility"] and binding.split == old["partition"]
          and dict(binding.sources)["diabetes"] == old["source_sha256"])
    with threadpool_limits(limits=1):
        results = [condition(session, spec, c)
                   for spec, c in zip(SPECS, old["conditions"], strict=True)]
    check(len({r["id"] for c in results for r in c["primary"] + c["sensitivity"]}) == 30)
    winner = best([g for c in results for g in c["groups"]])
    shared = {k: old[k] for k in ("environment", "manifest_sha256", "source_sha256",
                                 "assignment_sha256", "partition", "eligibility", "split_seed",
                                 "classes", "threshold", "metrics_sha256", "shuffle", "threads")}
    return dict(**shared, parent=PARENT, prior_sha256=EVIDENCE, runner_sha256=digest(__file__),
                engine_sha256=digest(logistic.__file__), conditions=results, session_seconds=init,
                weighting="null or pooled training N/(2*n_class) in class order via sample_weight",
                provisional=dict(feature_id=winner["feature_id"], grid=winner["grid"],
                                 artifact_seed=ARTIFACT_SEED, weighted=False),
                total_seconds=perf_counter() - start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    print(json.dumps(run(parser.parse_args().root), allow_nan=False))
