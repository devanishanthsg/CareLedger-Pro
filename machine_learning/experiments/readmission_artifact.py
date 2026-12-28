"""M06 fixed confirmation. Separate explicit training and synthetic verification modes."""
import argparse
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from statistics import mean
import subprocess
from tempfile import NamedTemporaryFile
from time import perf_counter, process_time

import numpy as np
from sklearn.dummy import DummyClassifier
from threadpoolctl import threadpool_limits

from machine_learning.experiments import readmission_selection as cv
from machine_learning.experiments.heart_artifact import digest, summary, SEEDS
from machine_learning.experiments.heart_selection import positive
from machine_learning.models import logistic, serialization
from machine_learning.models.state import State, identity
from machine_learning.preprocessing.boundaries import VerifiedPartitions

ROOT, DOCS, SPECS, check = cv.ROOT, cv.DOCS, cv.SPECS, cv.check
BASE = "8ddca04e0e66fcaa72057444a2ea5b2108b4d5c4"
LOCK = "1ceb917f819fbba990449e08fc25c0580267831bc1f4546bae692c1b2112dd65"
RESULTS = "d7a7e0d062d003e90799ec474126f2ae576678eb05bc350e3920f6f3ebc230c2"
KEYS = ("R02", "R01")
RETAIN = 42
OUTPUTS = ("readmission-validation-results.json", "model-artifact-manifest.json",
           "artifact-reproducibility-verification.json")


def clock():
    return perf_counter(), process_time()


def elapsed(start):
    return dict(wall=perf_counter()-start[0], cpu=process_time()-start[1])


def selection(raw, evidence):
    check(digest(raw) == LOCK and digest(evidence) == RESULTS)
    locked, study = json.loads(raw), json.loads(evidence)
    check(locked == dict(cv.lock(study), results_sha256=RESULTS))
    for spec, key, target in zip(SPECS, KEYS, (.191275423463295, .19272748928383793), strict=True):
        name = identity(spec)["feature_id"]
        groups = study["contexts"][name]
        scores = {k: mean(row["metrics"]["average_precision"] for row in g["folds"])
                  for k, g in groups.items()}
        check(min(scores, key=lambda k: (-scores[k], -cv.GRID[k].alpha, cv.GRID[k].eta0)) == key)
        check(scores[key] == target and locked["selections"][name]["config"] == asdict(cv.GRID[key]))
    return locked


def preflight():
    locked = selection((DOCS/"readmission-selection-lock.json").read_bytes(),
                       (DOCS/"readmission-cross-validation-results.json").read_bytes())
    info = locked["provenance"]
    check(info["features"] == [identity(s) for s in SPECS])
    raw = (ROOT/"docs/m02/partition-manifest.json").read_bytes()
    check(digest(raw) == info["manifest_sha256"])
    frozen = json.loads(raw)["studies"]["readmission"]
    check(not any(frozen["patient_overlaps"].values()))
    for part, expected in zip(("training", "validation", "testing"),
                              ((64786, 46425, 57605, 7181), (12957, 9330, 11521, 1436),
                               (12959, 9289, 11522, 1437)), strict=True):
        check(tuple(frozen["partitions"][part][k] for k in
                    ("records", "groups", "negative", "positive")) == expected)
    paths = [*info["sha256"], "machine_learning/experiments/readmission_artifact.py",
             "machine_learning/experiments/heart_artifact.py", "machine_learning/experiments/heart_selection.py",
             "tests/test_readmission_artifact.py"]
    return dict(base=BASE, lock_sha256=LOCK, results_sha256=RESULTS, artifact_seed=RETAIN,
                selections=locked["selections"], manifest_sha256=info["manifest_sha256"],
                sources=info["sources"], assignment_sha256=info["assignment_sha256"],
                counts=frozen["partitions"], patient_overlaps=frozen["patient_overlaps"],
                environment=dict(python=cv.platform.python_version(), sklearn=cv.sklearn.__version__,
                                 numpy=np.__version__, pandas=cv.pandas.__version__),
                source_sha256={p: digest((ROOT/p).read_bytes()) for p in paths},
                synthetic="np.eye(3, width, dtype=np.float32), SHA-256 of C-order [0,1] probabilities as <f8")


def validation(session, partition="validation"):
    check(partition == "validation")
    binding = session.binding("readmission")
    n = binding.counts[1]
    xs = [np.empty((n, spec.dimension), np.float32) for spec in SPECS]
    y = np.empty(n, np.int64)
    count = 0
    for values, label in session.supervised(binding, partition, cv.r.EXPANDED.inputs):
        check(count < n and label in (0, 1))
        fields = dict(zip(cv.r.EXPANDED.inputs, values, strict=True))
        for spec, matrix in zip(SPECS, xs, strict=True):
            matrix[count] = cv.r.transform(spec, {k: fields[k] for k in spec.inputs})
        y[count] = label
        count += 1
    check(count == n and all(np.isfinite(x).all() for x in xs))
    check(np.array_equal(xs[0], xs[1][:, :13]))
    return xs, y


def relative(spec):
    key = KEYS[SPECS.index(spec)]
    folder = identity(spec)["feature_id"].removeprefix("readmission-")
    return Path("artifacts/readmission") / folder / f"configuration-{key.lower()}-seed42.model.json"


def destination(root, spec):
    check(root.is_absolute() and root.is_dir() and root.resolve() == root)
    path = root / relative(spec)
    check(path.resolve() == path and not path.is_relative_to(ROOT.resolve()))
    check(all(not p.is_symlink() and not p.is_junction() for p in (path, *path.parents)))
    return path


def synthetic(spec, state):
    check(state.config == cv.GRID[KEYS[SPECS.index(spec)]])
    p = logistic.probabilities(spec, state, np.eye(3, spec.dimension, dtype=np.float32))
    positive(p, identity(spec)["classes"], 3)
    return digest(p.astype("<f8").tobytes())


def publish(root, spec, raw, expected):
    path = destination(root, spec)
    check(digest(raw) == expected)
    synthetic(spec, serialization.loads(raw, spec))
    path.parent.mkdir(parents=True, exist_ok=True)
    check(destination(root, spec) == path)
    with NamedTemporaryFile(dir=path.parent, delete_on_close=False) as tmp:
        tmp.write(raw)
        tmp.flush()
        os.fsync(tmp.fileno())
        tmp.close()
        os.link(tmp.name, path)


def verify(root, manifest):
    check(manifest["base"] == BASE and manifest["lock_sha256"] == LOCK and manifest["artifact_seed"] == 42)
    verified = {}
    for spec, key, record in zip(SPECS, KEYS, manifest["artifacts"], strict=True):
        meta = identity(spec)
        check(record["identity"] == meta and record["config"] == asdict(cv.GRID[key]))
        check(record["path"] == relative(spec).as_posix())
        path = destination(root, spec)
        check(path.is_file() and path.stat().st_size == record["bytes"] <= serialization.LIMIT)
        raw = path.read_bytes()
        check(digest(raw) == record["sha256"])
        restored = serialization.loads(raw, spec)
        check(serialization.dumps(restored) == raw)
        signal = synthetic(spec, restored)
        check(signal == record["synthetic_sha256"])
        verified[meta["feature_id"]] = signal
    return verified


def score(predict, classes, y, fit_time):
    start = clock()
    p = predict()
    inference = elapsed(start)
    start = clock()
    scores = cv.evaluate(y, positive(p, classes, len(y)), threshold=.5)
    check(list(map(sum, scores["confusion"])) == np.bincount(y).tolist())
    return dict(n=len(y), fit=fit_time, inference=inference, evaluation=elapsed(start), **scores)


def experiment(training, held):
    xs, y = training
    vs, vy = held
    refs, contexts, records, proofs, payloads = {}, {}, [], [], []
    check(SEEDS == (42, 123, 2026))
    for strategy in ("most_frequent", "prior"):
        dummy = DummyClassifier(strategy=strategy)
        x, v = np.zeros((len(y), 1)), np.zeros((len(vy), 1))
        start = clock()
        dummy.fit(x, y)
        refs[strategy] = score(lambda: dummy.predict_proba(v), dummy.classes_, vy, elapsed(start))

    for spec, key, x, v in zip(SPECS, KEYS, xs, vs, strict=True):
        meta = identity(spec)
        name = meta["feature_id"]
        rows = []

        def fit(seed):
            cfg = replace(cv.GRID[key], seed=seed)
            initial = State.zero(spec, cfg)
            start = clock()
            state = logistic.train(spec, initial, x, y)
            duration = elapsed(start)
            check(state.config == cfg)
            return state, duration

        for seed in SEEDS:
            state, duration = fit(seed)
            if seed == RETAIN:
                original = state
                raw = serialization.dumps(state)
            result = score(lambda: logistic.probabilities(spec, state, v), meta["classes"], vy, duration)
            rows.append(dict(seed=seed, **result))
        contexts[name] = dict(runs=rows, summary=summary(rows))
        start = clock()
        replica, duration = fit(RETAIN)
        repeated = serialization.dumps(replica)
        check(repeated == raw and digest(raw) == digest(repeated))
        signal = synthetic(spec, original)
        for candidate in (replica, serialization.loads(raw, spec)):
            check(candidate == original and serialization.dumps(candidate) == raw)
            check(all(a.tobytes() == b.tobytes() for a, b in
                      zip(original.extract(), candidate.extract(), strict=True)))
            check(synthetic(spec, candidate) == signal)
        proofs.append(dict(context=name, fit=duration, reproduction=elapsed(start),
                           replica_sha256=digest(repeated), identical_parameters=True,
                           identical_state=True, identical_bytes=True, synthetic_match=True))
        w, b = original.extract()
        records.append(dict(identity=meta, config=asdict(original.config), path=relative(spec).as_posix(),
                            bytes=len(raw), sha256=digest(raw), synthetic_sha256=signal,
                            shapes=[list(w.shape), list(b.shape)], raw_bytes=w.nbytes+b.nbytes,
                            validation=rows[0]["metrics"], confusion=rows[0]["confusion"]))
        payloads.append(raw)
    n = sum(len(c["runs"]) for c in contexts.values())
    passes = sum(cv.GRID[k].epochs*(len(SEEDS)+1) for k in KEYS)
    check((n, len(refs), len(proofs), passes) == (6, 2, 2, 80))
    return dict(primary=n, references=refs, contexts=contexts, passes=passes), records, proofs, payloads


def run(root):
    start = clock()
    check(not any((DOCS/name).exists() for name in OUTPUTS))
    check(not any(destination(root, spec).exists() for spec in SPECS))
    manifest = preflight()
    tick = clock()
    session = VerifiedPartitions(root)
    binding = session.binding("readmission")
    check(binding.assignment_sha256 == manifest["assignment_sha256"])
    check(binding.counts == (64786, 12957, 12959))
    check(all(dict(binding.sources)[k] == v for k, v in manifest["sources"].items()))
    stages = dict(authentication=elapsed(tick))
    print(stages, flush=True)
    tick = clock()
    xs, y, groups = cv.extract(session)
    check(len(np.unique(groups)) == 46425 and np.bincount(y).tolist() == [57605, 7181])
    del groups
    stages["training_extraction"] = elapsed(tick)
    tick = clock()
    vs, vy = validation(session)
    check(np.bincount(vy).tolist() == [11521, 1436])
    stages["validation_extraction"] = elapsed(tick)
    print("Both streams verified", stages, flush=True)
    tick = clock()
    with threadpool_limits(limits=1):
        result, records, proofs, payloads = experiment((xs, y), (vs, vy))
    stages["experiment"] = elapsed(tick)
    check(preflight() == manifest)
    manifest.update(artifacts=records, reproduction=proofs)
    tick = clock()
    for spec, raw, record in zip(SPECS, payloads, records, strict=True):
        publish(root, spec, raw, record["sha256"])
    verified = verify(root, manifest)
    stages["publication_and_reload"] = elapsed(tick)
    stages["total"] = elapsed(start)
    proof = dict(reproductions=proofs, verified=verified, reserved_evaluated=False, seconds=stages)
    if os.name == "nt":
        proof["peak_working_set_bytes"] = int(subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-Command", f"(Get-Process -Id {os.getpid()}).PeakWorkingSet64"]))
    for name, obj in zip(OUTPUTS, (result, manifest, proof), strict=True):
        with (DOCS/name).open("x", encoding="utf-8", newline="\n") as output:
            output.write(json.dumps(obj, allow_nan=False, indent=2)+"\n")
    print(stages, verified)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify-only", action="store_true")
    mode.add_argument("--execute-locked", action="store_true")
    args = parser.parse_args()
    if args.verify_only:
        with threadpool_limits(limits=1):
            print(json.dumps(verify(args.root, json.loads((DOCS/OUTPUTS[1]).read_bytes()))))
    else:
        run(args.root)
