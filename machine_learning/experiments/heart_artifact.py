"""Locked M05 confirmation. Only the explicit training mode may open populations."""
import argparse
from dataclasses import asdict, replace
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
from statistics import mean, stdev
from tempfile import NamedTemporaryFile
from time import perf_counter

import numpy as np
import pandas
import sklearn
from sklearn.dummy import DummyClassifier
from threadpoolctl import threadpool_limits

from machine_learning.experiments import heart_selection as cv
from machine_learning.experiments.heart_selection import ROOT, SPECS, check, identity
from machine_learning.models import logistic, serialization
from machine_learning.models.config import HeartConfig
from machine_learning.models.state import State
from machine_learning.preprocessing.boundaries import VerifiedPartitions

DOCS = ROOT / "docs/m05"
BASE = "afdb0a7bd10d52396814c2d10b3938adb347744c"
LOCK = "9138b2fe936150a015804dcfd304e86cf7dcbbdf440b80c7fdf11e6b467de45d"
RESULTS = "737a39658fbb6b07ec61e3e0b94fa9a00195f6e15f44307ac584281bde5d0f7d"
SEEDS = (42, 123, 2026)
RETAIN = 42
CONFIG = HeartConfig(seed=RETAIN, epochs=50, eta0=.01, alpha=.001)
SIZES = {"training": [117, 99], "validation": [23, 20]}
ENV = dict(python=platform.python_version(), sklearn=sklearn.__version__,
           numpy=np.__version__, pandas=pandas.__version__)


def digest(data):
    return sha256(data).hexdigest()


def selection(raw, evidence):
    check(digest(raw) == LOCK and digest(evidence) == RESULTS)
    locked, study = json.loads(raw), json.loads(evidence)
    check(cv.lock(study) == locked and cv.GRID["C08"] == CONFIG)
    for spec, expected in zip(SPECS, (.7288858521848985, .8889106468945387), strict=True):
        name = identity(spec)["feature_id"]
        groups = study["contexts"][name]
        scores = {k: mean(row["metrics"]["average_precision"] for row in g["folds"])
                  for k, g in groups.items()}
        for k, g in groups.items():
            check(g["summary"] == cv.summarize(g["folds"]))

        def rank(key):
            cfg = cv.GRID[key]
            return -scores[key], cfg.epochs, -cfg.alpha, cfg.eta0

        check(min(scores, key=rank) == "C08" and scores["C08"] == expected)
        check(locked["selections"][name]["config"] == asdict(CONFIG))
        check((scores["C08"] == scores["C06"]) == (spec == SPECS[0]))
    return locked["provenance"]


def preflight():
    provenance = selection((DOCS / "heart-selection-lock.json").read_bytes(),
                           (DOCS / "heart-cross-validation-results.json").read_bytes())
    check(all(provenance[k] == v for k, v in ENV.items()))
    frozen = provenance["frozen"]
    check(digest((ROOT / "docs/m02/partition-manifest.json").read_bytes()).upper()
          == frozen["manifest_sha256"])
    for spec, ref in zip(SPECS, frozen["specifications"], strict=True):
        meta = identity(spec)
        check(meta["feature_id"] == ref["id"] and meta["feature_sha256"] == ref["sha256"])
    sources = {p: digest((ROOT / p).read_bytes()) for p in provenance["sha256"]}
    check(sources == provenance["sha256"])
    for path in (Path(__file__), Path(serialization.__file__), ROOT / "tests/test_heart_artifact.py"):
        sources[path.relative_to(ROOT).as_posix()] = digest(path.read_bytes())
    return frozen, sources


def population(session, part):
    check(part in SIZES)
    if part == "training":
        return cv.aligned(session)
    keys = cv.heart.EXPANDED.inputs
    stream = session.supervised(session.binding("heart"), part, keys)
    xs = [np.empty((43, spec.dimension), dtype=np.float32) for spec in SPECS]
    y = np.empty(43, dtype=np.int64)
    for i, (values, label) in zip(range(43), stream, strict=True):
        row = dict(zip(keys, values, strict=True))
        check(label in (0, 1))
        y[i] = label
        for spec, x in zip(SPECS, xs, strict=True):
            v = cv.heart.transform(spec, {k: row[k] for k in spec.inputs})
            check(v.shape == (spec.dimension,) and v.dtype == np.float32 and np.isfinite(v).all())
            x[i] = v
    check(cv.counts(y) == SIZES[part] and np.array_equal(xs[0], xs[1][:, :6]))
    return xs, y


def relative(spec):
    check(spec in SPECS)
    folder = identity(spec)["feature_id"].removeprefix("heart-")
    return Path("artifacts/heart-disease") / folder / "configuration-c08-seed42.model.json"


def destination(root, spec):
    check(root.is_absolute() and root.is_dir() and root.resolve() == root)
    path = root / relative(spec)
    check(path.resolve() == path and not path.is_relative_to(ROOT.resolve()))
    check(all(not p.is_symlink() and not p.is_junction() for p in (path, *path.parents)))
    return path


def publish(root, spec, data, expected):
    path = destination(root, spec)
    check(digest(data) == expected and serialization.loads(data, spec).config == CONFIG)
    path.parent.mkdir(parents=True, exist_ok=True)
    check(destination(root, spec) == path)
    with NamedTemporaryFile(dir=path.parent, delete_on_close=False) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
        tmp.close()
        os.link(tmp.name, path)


def synthetic(spec, state):
    check(state.config == CONFIG)
    x = np.eye(3, spec.dimension, dtype=np.float32)
    p = logistic.probabilities(spec, state, x)
    cv.positive(p, identity(spec)["classes"], 3)
    return digest(p.astype("<f8").tobytes())


def verify(root, manifest):
    check(manifest["lock_sha256"] == LOCK and manifest["config"] == asdict(CONFIG))
    verified = {}
    for spec, record in zip(SPECS, manifest["artifacts"], strict=True):
        meta = identity(spec)
        check(record["identity"] == meta and record["path"] == relative(spec).as_posix())
        path = destination(root, spec)
        check(path.is_file() and path.stat().st_size == record["bytes"] <= serialization.LIMIT)
        raw = path.read_bytes()
        check(digest(raw) == record["sha256"])
        state = serialization.loads(raw, spec)
        check(serialization.dumps(state) == raw)
        verified[meta["feature_id"]] = synthetic(spec, state)
        check(verified[meta["feature_id"]] == record["synthetic_sha256"])
    return verified


def summary(rows):
    check(tuple(r["seed"] for r in rows) == SEEDS)
    stats = {}
    for k in rows[0]["metrics"]:
        v = [r["metrics"][k] for r in rows if r["metrics"][k] is not None]
        stats[k] = dict(defined=len(v), mean=mean(v) if v else None,
                        sample_sd=stdev(v) if len(v) > 1 else None,
                        minimum=min(v, default=None), maximum=max(v, default=None))
    return stats


def fit(spec, seed, x, y):
    check(seed in SEEDS and cv.counts(y) == SIZES["training"])
    cfg = replace(CONFIG, seed=seed)
    initial = State.zero(spec, cfg)
    tick = perf_counter()
    state = logistic.train(spec, initial, x, y)
    elapsed = perf_counter() - tick
    check(state.config == cfg)
    return state, elapsed


def score(predict, classes, y, elapsed):
    check(cv.counts(y) == SIZES["validation"])
    start = perf_counter()
    p = predict()
    tick = perf_counter()
    scores = cv.evaluate(y, cv.positive(p, classes, len(y)), threshold=.5)
    check(list(map(sum, scores["confusion"])) == SIZES["validation"])
    return dict(n=len(y), fit_seconds=elapsed, inference_seconds=tick-start,
                evaluation_seconds=perf_counter()-tick, **scores)


def experiment(training, validation):
    xs, y = training
    vs, vy = validation
    check(cv.counts(y) == SIZES["training"] and cv.counts(vy) == SIZES["validation"])
    references = {}
    for strategy in cv.BASELINES:
        dummy = DummyClassifier(strategy=strategy)
        x, v = np.zeros((len(y), 1)), np.zeros((len(vy), 1))
        tick = perf_counter()
        dummy.fit(x, y)
        elapsed = perf_counter() - tick
        references[strategy] = score(lambda: dummy.predict_proba(v), dummy.classes_, vy, elapsed)

    contexts, artifacts, proofs, payloads = {}, [], [], []
    for spec, x, v in zip(SPECS, xs, vs, strict=True):
        meta = identity(spec)
        rows = []
        for seed in SEEDS:
            state, elapsed = fit(spec, seed, x, y)
            if seed == RETAIN:
                original = state
                data = serialization.dumps(original)
            result = score(lambda: logistic.probabilities(spec, state, v), meta["classes"], vy, elapsed)
            rows.append(dict(seed=seed, **result))
        contexts[meta["feature_id"]] = dict(runs=rows, summary=summary(rows))
        other, elapsed = fit(spec, RETAIN, x, y)
        replica = serialization.dumps(other)
        check(data == replica and digest(data) == digest(replica))
        loaded = serialization.loads(data, spec)
        check(serialization.dumps(loaded) == data)
        signal = synthetic(spec, original)
        for candidate in (other, loaded):
            check(synthetic(spec, candidate) == signal)
            check(all(a.tobytes() == b.tobytes() for a, b in
                      zip(original.extract(), candidate.extract(), strict=True)))
        w, b = original.extract()
        artifacts.append(dict(identity=meta, path=relative(spec).as_posix(), bytes=len(data),
                              sha256=digest(data), synthetic_sha256=signal,
                              shapes=[list(w.shape), list(b.shape)], raw_bytes=w.nbytes+b.nbytes,
                              validation=rows[0]["metrics"], confusion=rows[0]["confusion"]))
        proofs.append(dict(context=meta["feature_id"], fit_seconds=elapsed,
                           replica_sha256=digest(replica), identical_parameters=True,
                           identical_bytes=True, synthetic_match=True))
        payloads.append(data)
    n = sum(len(c["runs"]) for c in contexts.values())
    check((n, len(references), len(proofs)) == (6, 2, 2))
    return dict(primary=n, references=references, contexts=contexts,
                passes=(n+len(proofs))*CONFIG.epochs), artifacts, proofs, payloads


def run(root):
    start = perf_counter()
    frozen, sources = preflight()
    for spec in SPECS:
        check(not destination(root, spec).exists())
    session = VerifiedPartitions(root)
    binding = session.binding("heart")
    check(binding.counts == (216, 43, 44) and binding.assignment_sha256 == frozen["assignment_sha256"])
    check(binding.split == frozen["partition"] and binding.eligibility == frozen["eligibility"]
          and dict(binding.sources)["heart"] == frozen["source_sha256"])
    verified = perf_counter()
    training = population(session, "training")
    validation = population(session, "validation")
    ready = perf_counter()
    results, records, proofs, payloads = experiment(training, validation)
    trained = perf_counter()
    manifest = dict(dataset="UCI Cleveland Heart Disease", frozen=frozen, base=BASE,
                    lock_sha256=LOCK, cv_sha256=RESULTS, grid="C08", config=asdict(CONFIG),
                    settings=CONFIG.settings(), artifact_seed=RETAIN, schema_revision=1,
                    synthetic="np.eye(3, dimension, dtype=float32), SHA-256 of C-order little-endian float64 probability pairs",
                    environment=ENV, source_sha256=sources, artifacts=records,
                    reproduction=proofs, status="research only, scientific review pending")
    for spec, raw, record in zip(SPECS, payloads, records, strict=True):
        publish(root, spec, raw, record["sha256"])
    checks = verify(root, manifest)
    return results, manifest, dict(reproductions=proofs, verified=checks, reserved_evaluated=False,
                                   seconds=dict(verification=verified-start, extraction=ready-verified,
                                                experiment=trained-ready, total=perf_counter()-start))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify-only", action="store_true")
    mode.add_argument("--train", action="store_true")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        if args.verify_only:
            output = verify(args.root, json.loads((DOCS / "model-artifact-manifest.json").read_bytes()))
        else:
            output = run(args.root)
    print(json.dumps(output, allow_nan=False))
