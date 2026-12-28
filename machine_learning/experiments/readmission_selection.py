"""M06 selection. Only aggregate evidence leaves the training process."""
import argparse
from dataclasses import asdict
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import platform
from statistics import mean, stdev
import subprocess
from time import perf_counter

import numpy as np
import pandas
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import StratifiedGroupKFold
from threadpoolctl import threadpool_limits

from machine_learning.evaluation.binary_metrics import evaluate
from machine_learning.feature_engineering import readmission as r
from machine_learning.models import logistic
from machine_learning.models.config import ReadmissionConfig
from machine_learning.models.state import State, identity
from machine_learning.preprocessing.boundaries import VerifiedPartitions

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/m06"
BASE = "598dc627bcc278af3a6a9e14426d6374fafca804"
SEED = 314159
SPECS = (r.MINIMAL, r.EXPANDED)
GRID = {f"R{i:02}": ReadmissionConfig(eta0=rate, alpha=alpha, seed=42)
        for i, (rate, alpha) in enumerate(product((.001, .01), (.0001, .001)), 1)}
AP = "average_precision"


def check(ok):
    if not ok:
        raise ValueError("Readmission selection invariant failed")


def extract(session, partition="training"):
    check(partition == "training")
    binding = session.binding(r.TASK)
    n = binding.counts[0]
    matrices = [np.empty((n, spec.dimension), np.float32) for spec in SPECS]
    labels = np.empty(n, np.int64)
    groups = np.empty(n, np.int64)
    count = 0
    with session.grouped_training(binding, r.EXPANDED.inputs) as rows:
        for values, outcome, token in rows:
            check(count < n and outcome in (0, 1) and type(token) is int and token >= 0)
            fields = dict(zip(r.EXPANDED.inputs, values, strict=True))
            matrices[0][count] = r.transform(r.MINIMAL, {k: fields[k] for k in r.MINIMAL.inputs})
            matrices[1][count] = r.transform(r.EXPANDED, fields)
            labels[count], groups[count] = outcome, token
            count += 1
    check(count == n)
    aligned(matrices, labels, groups)
    return matrices, labels, groups


def aligned(matrices, y, groups):
    check(y.shape == groups.shape == (len(y),) and np.array_equal(np.unique(y), [0, 1]))
    for x, width in zip(matrices, (13, 25), strict=True):
        check(x.dtype == np.float32 and x.shape == (len(y), width) and np.isfinite(x).all())
    check(np.array_equal(matrices[0], matrices[1][:, :13]))


def inventory(y, groups):
    neg, pos = np.bincount(y, minlength=2).tolist()
    check(min(neg, pos) > 0)
    return dict(n=len(y), patients=len(np.unique(groups)), negative=neg, positive=pos, prevalence=pos/len(y))


def audit(folds, y, groups):
    check(len(folds) == 3)
    indices = np.arange(len(y))
    held = set()
    coverage = np.zeros(len(y), int)
    sizes = []
    for i, (fit, test) in enumerate(folds, 1):
        check(np.array_equal(np.sort(np.concatenate((fit, test))), indices))
        patients = set(groups[test])
        check(patients.isdisjoint(groups[fit]) and patients.isdisjoint(held))
        held.update(patients)
        coverage[test] += 1
        sizes.append(dict(fold=i, fit=inventory(y[fit], groups[fit]),
                          held_out=inventory(y[test], groups[test]), patient_overlap=0, encounter_overlap=0))
    check(np.all(coverage == 1) and held == set(groups))
    return sizes


def schedule(y, groups):
    splitter = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=SEED)
    folds = list(splitter.split(np.zeros(len(y)), y, groups))
    return folds, audit(folds, y, groups)


def stats(values):
    valid = [v for v in values if v is not None]
    check(all(np.isfinite(valid)))
    return dict(defined=len(valid), mean=mean(valid) if valid else None,
                sample_sd=stdev(valid) if len(valid) > 1 else None,
                minimum=min(valid, default=None), maximum=max(valid, default=None))


def summarize(rows):
    check([row["fold"] for row in rows] == [1, 2, 3])
    return {k: stats([row["metrics"][k] for row in rows]) for k in rows[0]["metrics"]}


def select(candidates):
    check(set(candidates) == set(GRID))
    scores = {}
    for key, group in candidates.items():
        metric = summarize(group["folds"])[AP]
        check(metric["defined"] == 3 and metric == group["summary"][AP])
        scores[key] = metric["mean"]
    winner = min(GRID, key=lambda k: (-scores[k], -GRID[k].alpha, GRID[k].eta0))
    return dict(id=winner, config=asdict(GRID[winner]), mean_ap=scores[winner], sample_weight=None)


def paired(primary, weighted):
    result = {}
    for key in primary["summary"]:
        rows = []
        for a, b in zip(primary["folds"], weighted["folds"], strict=True):
            check((a["fold"], a["n"]) == (b["fold"], b["n"]))
            u, w = a["metrics"][key], b["metrics"][key]
            rows.append(dict(fold=a["fold"], unweighted=u, weighted=w,
                             difference=None if None in (u, w) else w-u))
        result[key] = dict(folds=rows, summary=stats([row["difference"] for row in rows]))
    return result


def balanced(y):
    counts = np.bincount(y)
    classes = logistic.balanced_weights(y)
    samples = classes[y]
    check(samples.shape == y.shape and np.isfinite(samples).all() and (samples > 0).all())
    check(np.array_equal(classes, len(y)/(2.0*counts)))
    masses = np.bincount(y, weights=samples)
    check(np.allclose(masses, len(y)/2, rtol=1e-10, atol=0))
    check(np.isclose(samples.sum(), len(y), rtol=1e-12, atol=0))
    return samples, dict(class_weights=classes.tolist(), class_mass=masses.tolist())


def experiment(matrices, y, groups, *, report=False):
    aligned(matrices, y, groups)
    folds, sizes = schedule(y, groups)
    if report:
        print(json.dumps(sizes), flush=True)
        for size in sizes:
            check(abs(size["held_out"]["n"]*3/len(y)-1) <= .10)
            check(all(abs(size[k]["prevalence"]-y.mean()) <= .02 for k in ("fit", "held_out")))
    totals = dict(primary=0, dummy=0, weighted=0, passes=0)

    def series(key, spec=None, x=None, weighted=False):
        rows = []
        for i, (fit, test) in enumerate(folds, 1):
            labels = y[fit]
            extra = {}
            if spec is None:
                model = DummyClassifier(strategy=key)
                train_x, test_x = np.zeros((len(fit), 1)), np.zeros((len(test), 1))
                start = perf_counter()
                model.fit(train_x, labels)
                elapsed = perf_counter()-start
                totals["dummy"] += 1
                classes = model.classes_
                start = perf_counter()
                p = model.predict_proba(test_x)
            else:
                cfg = GRID[key]
                initial = State.zero(spec, cfg)
                train_x, test_x = x[fit], x[test]
                weights = None
                if weighted:
                    weights, extra = balanced(labels)
                start = perf_counter()
                state = logistic.train(spec, initial, train_x, labels, sample_weight=weights)
                elapsed = perf_counter()-start
                check(state.config == cfg)
                totals["weighted" if weighted else "primary"] += 1
                totals["passes"] += cfg.epochs
                classes = identity(spec)["classes"]
                start = perf_counter()
                p = logistic.probabilities(spec, state, test_x)
            inference = perf_counter()-start
            check(np.array_equal(classes, [0, 1]) and p.shape == (len(test), 2))
            check(np.isfinite(p).all() and np.allclose(p.sum(axis=1), 1., atol=1e-15, rtol=0))
            scores = evaluate(y[test], p[:, 1], threshold=.5)
            check(list(map(sum, scores["confusion"])) == np.bincount(y[test]).tolist())
            rows.append(dict(fold=i, n=len(test), fit_seconds=elapsed, inference_seconds=inference,
                             **scores, **extra))
        return dict(folds=rows, summary=summarize(rows))

    refs = {key: series(key) for key in ("most_frequent", "prior")}
    contexts = {identity(spec)["feature_id"]: {k: series(k, spec, x) for k in GRID}
                for spec, x in zip(SPECS, matrices, strict=True)}
    selections = {name: select(candidates) for name, candidates in contexts.items()}
    sensitivity = {}
    for spec, x in zip(SPECS, matrices, strict=True):
        name = identity(spec)["feature_id"]
        key = selections[name]["id"]
        weighted = series(key, spec, x, True)
        sensitivity[name] = dict(id=key, weighted=weighted, paired=paired(contexts[name][key], weighted))
    check(selections == {name: select(c) for name, c in contexts.items()})
    check(totals == dict(primary=24, dummy=6, weighted=6, passes=300))
    return dict(folds=sizes, population=inventory(y, groups), references=refs, contexts=contexts,
                selections=selections, sensitivity=sensitivity, totals=totals)


def lock(result):
    check(result["selections"] == {k: select(v) for k, v in result["contexts"].items()})
    return dict(status="locked before fixed validation", provenance=result["provenance"],
                selections=result["selections"], rule="maximum equal mean of three full-precision APs, "
                "then larger alpha, then smaller eta0. Unweighted only. No sensitivity substitution.")


def provenance():
    manifest = (ROOT/"docs/m02/partition-manifest.json").read_bytes()
    digest = sha256(manifest).hexdigest()
    check(digest == "a3a783a92fb94e72c8bd1af98f1153cdba263d24767765cfcda15f6cd53ddd0a")
    frozen = json.loads(manifest)
    study = frozen["studies"][r.TASK]
    sources = {k: frozen["source_sha256"][k] for k in ("readmission", "mapping")}
    previous = json.loads((DOCS/"synthetic-training-verification.json").read_bytes())
    features = [identity(spec) for spec in SPECS]
    check([f["feature_sha256"] for f in features] == previous["feature_sha256"])
    paths = [*previous["m06_source_sha256"], "machine_learning/experiments/readmission_selection.py",
             "tests/test_readmission_selection.py", "machine_learning/evaluation/binary_metrics.py",
             "machine_learning/feature_engineering/transformations.py", "docs/m03/feature-registry.json",
             "docs/m06/scientific-experiment-protocol.md", "docs/m06/grouped-training-access-contract.md"]
    hashes = {p: sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    check(all(hashes[p] == v for p, v in previous["m06_source_sha256"].items()))
    return dict(base=BASE, dataset="UCI 296", sources=sources, manifest_sha256=digest,
                assignment_sha256=study["assignment_sha256"], eligibility=frozen["eligibility"],
                partition=frozen["version"], outer_seed=frozen["seed"], split="training",
                features=features, splitter="StratifiedGroupKFold", n_splits=3, shuffle=True,
                inner_seed=SEED, training_seed=42, threshold=.5, primary_weight=None,
                grid={k: asdict(v) for k, v in GRID.items()}, threads=1, initialization="fresh zeros",
                python=platform.python_version(), sklearn=sklearn.__version__, numpy=np.__version__,
                pandas=pandas.__version__, sha256=hashes)


def run(root):
    start = perf_counter()
    info = provenance()
    session = VerifiedPartitions(root)
    binding = session.binding(r.TASK)
    check(binding.counts == (64786, 12957, 12959))
    check(binding.assignment_sha256 == info["assignment_sha256"])
    check(all(dict(binding.sources)[k] == v for k, v in info["sources"].items()))
    verified = perf_counter()
    matrices, y, groups = extract(session)
    check(len(y) == 64786 and len(np.unique(groups)) == 46425 and np.bincount(y).tolist() == [57605, 7181])
    extracted = perf_counter()
    print("Complete verified extraction", inventory(y, groups), flush=True)
    with threadpool_limits(limits=1):
        result = experiment(matrices, y, groups, report=True)
    end = perf_counter()
    result["provenance"] = info
    result["seconds"] = dict(verification=verified-start, extraction=extracted-verified,
                             experiment=end-extracted, total=end-start)
    check(info == provenance())
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--execute-training-only", required=True, action="store_true")
    args = parser.parse_args()
    path = DOCS/"readmission-cross-validation-results.json"
    check(not path.exists() and not (DOCS/"readmission-selection-lock.json").exists())
    evidence = run(args.root)
    if os.name == "nt":
        evidence["peak_working_set_bytes"] = int(subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-Command", f"(Get-Process -Id {os.getpid()}).PeakWorkingSet64"]))
    lock(evidence)
    payload = json.dumps(evidence, allow_nan=False, indent=2)
    with path.open("x", encoding="utf-8", newline="\n") as output:
        output.write(payload + "\n")
    print(evidence["totals"], evidence["seconds"], flush=True)
