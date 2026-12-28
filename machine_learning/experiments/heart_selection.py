"""M05 training-only selection. The CLI emits aggregate evidence only."""
import argparse
from dataclasses import asdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import platform
from statistics import mean, stdev
from time import perf_counter

import numpy as np
import pandas
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import StratifiedKFold
from threadpoolctl import threadpool_limits

from machine_learning.evaluation.binary_metrics import evaluate
from machine_learning.feature_engineering import heart
from machine_learning.models.config import HeartConfig
from machine_learning.models.logistic import probabilities, train
from machine_learning.models.state import State, identity
from machine_learning.preprocessing.boundaries import VerifiedPartitions

ROOT = Path(__file__).resolve().parents[2]
SPECS = (heart.MINIMAL, heart.EXPANDED)
GRID = {f"C{i:02}": HeartConfig(eta0=r, alpha=a, epochs=n, seed=42)
        for i, (r, a, n) in enumerate(product((.001, .01), (.0001, .001), (10, 50)), 1)}
BASELINES = ("most_frequent", "prior")
SEED = 314159


def check(ok):
    if not ok:
        raise ValueError("Heart selection invariant failed")


def aligned(session, partition="training"):
    check(partition == "training")
    keys = heart.EXPANDED.inputs
    stream = session.supervised(session.binding("heart"), partition, keys)
    matrices = [np.empty((216, d), dtype=np.float32) for d in (6, 18)]
    labels = np.empty(216, dtype=np.int64)
    for i, (values, label) in zip(range(216), stream, strict=True):
        row = dict(zip(keys, values, strict=True))
        check(label in (0, 1))
        labels[i] = label
        for spec, x in zip(SPECS, matrices, strict=True):
            v = heart.transform(spec, {k: row[k] for k in spec.inputs})
            check(v.shape == (spec.dimension,) and v.dtype == np.float32 and np.isfinite(v).all())
            x[i] = v
    check(np.bincount(labels).tolist() == [117, 99])
    check(np.array_equal(matrices[0], matrices[1][:, :6]))
    return matrices, labels


def counts(y):
    check(np.array_equal(np.unique(y), [0, 1]))
    return np.bincount(y).tolist()


def schedule(y):
    check(counts(y) == [117, 99])
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    folds = list(splitter.split(np.zeros(len(y)), y))
    check(len(folds) == 5)
    population = np.arange(len(y))
    for fit, hold in folds:
        check(len(hold) in (43, 44) and len(fit) in (172, 173))
        check(np.array_equal(np.sort(np.concatenate((fit, hold))), population))
        counts(y[fit])
        counts(y[hold])
    check(np.array_equal(np.sort(np.concatenate([b for _, b in folds])), population))
    return folds


def positive(p, classes, n):
    check(np.array_equal(classes, [0, 1]) and p.shape == (n, 2))
    check(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all())
    check(np.allclose(p.sum(axis=1), 1., atol=1e-15, rtol=0))
    return p[:, 1]


def summarize(rows):
    check(len(rows) == 5)
    result = {}
    for key in rows[0]["metrics"]:
        values = [r["metrics"][key] for r in rows if r["metrics"][key] is not None]
        check(all(np.isfinite(v) and 0 <= v <= 1 for v in values))
        result[key] = dict(defined=len(values), mean=mean(values) if values else None,
                           sample_sd=stdev(values) if len(values) > 1 else None,
                           minimum=min(values, default=None), maximum=max(values, default=None))
    check(result["average_precision"]["defined"] == 5)
    return result


def select(groups):
    check(set(groups) == set(GRID))

    def rank(key):
        ap = groups[key]["summary"]["average_precision"]
        check(ap["defined"] == 5 and 0 <= ap["mean"] <= 1)
        cfg = GRID[key]
        return -ap["mean"], cfg.epochs, -cfg.alpha, cfg.eta0

    key = min(groups, key=rank)
    return dict(candidate=key, config=asdict(GRID[key]),
                average_precision=groups[key]["summary"]["average_precision"])


def experiment(matrices, y):
    check(len(matrices) == 2 and np.array_equal(matrices[0], matrices[1][:, :6]))
    folds = schedule(y)
    sizes = [dict(fold=i, training=counts(y[t]), held_out=counts(y[h]))
             for i, (t, h) in enumerate(folds, 1)]
    totals = dict(primary=0, baseline=0, passes=0)

    def group(key, spec=None, x=None):
        rows = []
        for number, (fit, hold) in enumerate(folds, 1):
            target = y[fit]
            if spec is None:
                model = DummyClassifier(strategy=key)
                placeholder = np.zeros((len(fit), 1))
                start = perf_counter()
                model.fit(placeholder, target)
                elapsed = perf_counter() - start
                p = model.predict_proba(np.zeros((len(hold), 1)))
                classes = model.classes_
                check(np.all(p == p[0]))
                totals["baseline"] += 1
            else:
                cfg = GRID[key]
                initial = State.zero(spec, cfg)
                inputs = x[fit]
                start = perf_counter()
                state = train(spec, initial, inputs, target)
                elapsed = perf_counter() - start
                check(state.config == cfg)
                p = probabilities(spec, state, x[hold])
                classes = identity(state.spec)["classes"]
                totals["primary"] += 1
                totals["passes"] += cfg.epochs
            scores = evaluate(y[hold], positive(p, classes, len(hold)), threshold=.5)
            check(list(map(sum, scores["confusion"])) == sizes[number - 1]["held_out"])
            rows.append(dict(fold=number, n=len(hold), fit_seconds=elapsed, **scores))
        return dict(folds=rows, summary=summarize(rows))

    references = {key: group(key) for key in BASELINES}
    contexts = {}
    for spec, x in zip(SPECS, matrices, strict=True):
        check(x.shape == (216, spec.dimension) and x.dtype == np.float32 and np.isfinite(x).all())
        contexts[identity(spec)["feature_id"]] = {k: group(k, spec, x) for k in GRID}
    check(totals == dict(primary=80, baseline=10, passes=2400))
    return dict(folds=sizes, references=references, contexts=contexts, totals=totals)


def lock(result):
    check(set(result["contexts"]) == {identity(s)["feature_id"] for s in SPECS})
    return dict(status="locked before fixed validation", provenance=result["provenance"],
                rule="max mean of five held-out APs, then fewer epochs, larger alpha, smaller eta0",
                change_control="Explicit protocol review required. No validation-based reselection.",
                selections={name: select(groups) for name, groups in result["contexts"].items()})


def run(root):
    start = perf_counter()
    plan = json.loads((ROOT / "docs/m05/model-training-plan.json").read_bytes())
    frozen = plan["frozen"]
    raw = (ROOT / "docs/m02/partition-manifest.json").read_bytes()
    check(sha256(raw).hexdigest().upper() == frozen["manifest_sha256"])
    check(json.loads(raw)["studies"]["heart"]["partitions"] == frozen["counts"])
    for spec, ref in zip(SPECS, frozen["specifications"], strict=True):
        meta = identity(spec)
        check(meta["feature_id"] == ref["id"] and meta["feature_sha256"] == ref["sha256"])
    session = VerifiedPartitions(root)
    binding = session.binding("heart")
    check(binding.counts == (216, 43, 44) and frozen["split_seed"] == 42)
    check(binding.assignment_sha256 == frozen["assignment_sha256"] and
          binding.eligibility == frozen["eligibility"] and binding.split == frozen["partition"]
          and dict(binding.sources)["heart"] == frozen["source_sha256"])
    verified = perf_counter()
    matrices, y = aligned(session)
    extracted = perf_counter()
    with threadpool_limits(limits=1):
        result = experiment(matrices, y)
    completed = perf_counter()
    paths = ["machine_learning/" + name + ".py" for name in (
        "experiments/heart_selection", "models/config", "models/state", "models/logistic",
        "evaluation/binary_metrics", "feature_engineering/heart", "feature_engineering/transformations",
        "feature_engineering/compatibility", "preprocessing/boundaries", "preprocessing/eligibility",
        "preprocessing/partitioning")] + ["docs/m05/model-training-plan.json", "docs/m03/feature-registry.json"]
    result["provenance"] = dict(base="f6dbf60c6d4a34b97fdbd6591dfdfd35b18d0e6d",
        frozen=frozen, split="training", splitter="StratifiedKFold", folds=5, shuffle=True,
        inner_seed=SEED, training_seed=42, settings=GRID["C01"].settings(),
        grid={k: asdict(v) for k, v in GRID.items()}, initialization="fresh zeros",
        order="PCG64 SeedSequence([42,0,0,epoch])", threads=1, sample_weight=None,
        python=platform.python_version(), sklearn=sklearn.__version__, numpy=np.__version__,
        pandas=pandas.__version__, sha256={p: sha256((ROOT / p).read_bytes()).hexdigest() for p in paths})
    result["provenance"]["settings"].pop("eta0")
    result["provenance"]["settings"].pop("alpha")
    locked = lock(result)
    result["seconds"] = dict(verification=verified-start, extraction=extracted-verified,
                             experiment=completed-extracted, total=perf_counter()-start)
    return result, locked


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    print(json.dumps(run(parser.parse_args().root), allow_nan=False))
