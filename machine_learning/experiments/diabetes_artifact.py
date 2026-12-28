"""Reproduce one reviewed engineering candidate. Never export parameters to Git."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter

import numpy as np
from threadpoolctl import threadpool_limits

from machine_learning.experiments import diabetes_selection as study
from machine_learning.experiments.diabetes_baseline import (
    DOCS, State, VerifiedPartitions, check, diabetes, evaluate, features, identity)
from machine_learning.models import logistic, serialization

ROOT = DOCS.parent
REL = Path("artifacts/diabetes/expanded-v2/configuration-c-seed42.model.json")
SPEC = diabetes.EXPANDED
CFG = study.config("C", 42)
ID = "diabetes-expanded-v2-C-42"
PARENT = "398b394e3719adcc3a23f194b2ce37e64855b0a0"
PINS = {
    "selected-model-configuration.json": "a088fa87d41de07058c6fee1f8a75619b4093114d8c601b9acd1bd84cc059ea4",
    "hyperparameter-experiment-results.json": "0e0726eb9e6f7d7e961c1bb20ab954b841057d8a8e3876bf4282d6335bc67021",
}


def historical(selection, evidence):
    meta = identity(SPEC)
    check(selection["feature"] == meta and selection["config"] == study.settings(CFG))
    check(selection["assignment_sha256"] == evidence["assignment_sha256"])
    expected = dict(feature_id=meta["feature_id"], grid="C", artifact_seed=42, weighted=False)
    check(evidence["provisional"] == expected and all(selection[k] == v for k, v in expected.items()))
    rows = [r for c in evidence["conditions"] for r in c["primary"]
            if r["feature_id"] == meta["feature_id"] and r["grid"] == "C" and r["seed"] == 42]
    check(len(rows) == 1)
    row = rows[0]
    check(row["id"] == ID and row["feature_sha256"] == meta["feature_sha256"] and
          row["config"] == selection["config"] and row["family"] == "SGDClassifier" and
          row["weights"] is None and row["parameter_bytes"] == 168 and
          row["training"] == 177891 and row["validation"] == 35579 and
          row["training_counts"] == study.COUNTS["training"] and
          row["validation_counts"] == study.COUNTS["validation"])
    return row


def reference():
    old = study.prior()
    files = []
    for name, expected in PINS.items():
        raw = (DOCS / "m04" / name).read_bytes()
        check(sha256(raw).hexdigest() == expected)
        files.append(json.loads(raw))
    selection, evidence = files
    for key in ("environment", "source_sha256", "manifest_sha256", "assignment_sha256",
                "eligibility", "partition", "split_seed", "classes", "threshold", "metrics_sha256"):
        check(old[key] == evidence[key])
    check(study.digest(logistic.__file__) == evidence["engine_sha256"])
    check(study.digest(study.__file__) == evidence["runner_sha256"])
    return historical(selection, evidence), evidence


def destination(root):
    check(root.is_absolute() and ".." not in root.parts and root.is_dir())
    check(root.resolve() == root and not root.is_relative_to(ROOT.resolve()))
    path = root / REL
    for p in [path, *path.parents]:
        check(not p.is_symlink() and not p.is_junction())
    check(path.resolve() == path and not path.is_relative_to(ROOT.resolve()))
    return path


def trusted(data, expected):
    actual = sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f"Expected SHA-256 {expected}, found {actual}")
    state = serialization.loads(data, SPEC)
    check(state.config == CFG and serialization.dumps(state) == data)
    return state


def restore(path, expected):
    check(path.is_file() and not path.is_symlink() and path.stat().st_size <= serialization.LIMIT)
    return trusted(path.read_bytes(), expected)


def retain(root, data, expected):
    trusted(data, expected)
    path = destination(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    check(destination(root) == path)
    with NamedTemporaryFile(dir=path.parent, delete_on_close=False) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
        tmp.close()
        try:
            # Atomic no-replace publication on the same volume.
            os.link(tmp.name, path)
            return "created"
        except FileExistsError:
            restore(path, expected)
            check(path.read_bytes() == data)
            return "reused"


def verify_scores(scores, row):
    check(scores["confusion"] == row["confusion"] and scores["undefined"] == row["undefined"])
    check(scores["metrics"].keys() == row["metrics"].keys())
    for key, value in scores["metrics"].items():
        prior = row["metrics"][key]
        check(value is prior if None in (value, prior) else abs(value - prior) <= 1e-12)


def synthetic(state):
    x = np.eye(3, SPEC.dimension, dtype=np.float32)
    p = logistic.probabilities(SPEC, state, x)
    check(np.array_equal(p, logistic.probabilities(SPEC, state, x)))
    return sha256(p.tobytes()).hexdigest()


def manifest(row, evidence, scores, data):
    meta = identity(SPEC)
    trusted(data, row["state_sha256"])
    sources = [Path(__file__), Path(study.__file__), Path(study.base.__file__),
               Path(logistic.__file__), Path(serialization.__file__), Path(diabetes.__file__),
               Path(evaluate.__code__.co_filename), ROOT / "machine_learning/models/state.py",
               ROOT / "machine_learning/models/config.py", ROOT / "machine_learning/preprocessing/boundaries.py"]
    shared = {k: evidence[k] for k in ("environment", "source_sha256", "manifest_sha256",
                                       "assignment_sha256", "eligibility", "partition", "split_seed")}
    return dict(**shared, model_id=ID, status="provisional", research_only=True,
                scientific_approval="pending", feature=meta, artifact_schema_revision=meta["revision"],
                input_dtype="float32", parameter_count=21, parameter_bytes=168,
                serialized_bytes=len(data), artifact_sha256=sha256(data).hexdigest(),
                external_path=REL.as_posix(), estimator="SGDClassifier", grid="C",
                config=study.settings(CFG), weighted=False, training=177891, validation=35579,
                historical_id=row["id"], historical_state_sha256=row["state_sha256"],
                reproduced=True, metrics=scores["metrics"], confusion=scores["confusion"],
                evidence_sha256=PINS, baseline_commit=PARENT,
                code_sha256={p.relative_to(ROOT).as_posix(): study.digest(p) for p in sources})


def run(root):
    start = perf_counter()
    row, evidence = reference()
    expected = row["state_sha256"]
    path = destination(root)
    if path.exists():
        restore(path, expected)
    times = {}

    def timed(name, func, *args):
        tick = perf_counter()
        result = func(*args)
        times[name] = perf_counter() - tick
        return result

    session = timed("session", VerifiedPartitions, root)
    binding = session.binding("diabetes")
    check(binding.assignment_sha256 == evidence["assignment_sha256"] and
          binding.split == evidence["partition"] and binding.eligibility == evidence["eligibility"]
          and dict(binding.sources)["diabetes"] == evidence["source_sha256"])
    x, y = timed("training_features", features, session, SPEC, "training", study.COUNTS["training"])
    vx, vy = timed("validation_features", features, session, SPEC, "validation", study.COUNTS["validation"])
    state = timed("fit", logistic.train, SPEC, State.zero(SPEC, CFG), x, y)
    data = timed("serialize", serialization.dumps, state)
    trusted(data, expected)
    check(len(data) == row["serialized_bytes"])
    w, b = state.extract()
    check(w.shape == (1, 20) and b.shape == (1,) and w.nbytes + b.nbytes == 168)
    p = timed("inference", logistic.probabilities, SPEC, state, vx)
    scores = timed("evaluation", evaluate, vy, p[:, 1], CFG.threshold)
    verify_scores(scores, row)
    action = timed("retain", retain, root, data, expected)
    saved = timed("restore", restore, path, expected)
    check(path.stat().st_size == len(data) and path.read_bytes() == data)
    check(all(np.array_equal(a, z) for a, z in zip(state.extract(), saved.extract(), strict=True)))
    q = timed("reload_inference", logistic.probabilities, SPEC, saved, vx)
    check(np.array_equal(p, q) and np.array_equal(p[:, 1] >= .5, logistic.classify(SPEC, saved, vx)))
    result = manifest(row, evidence, scores, data)
    return dict(manifest=result, action=action, historical_metrics=row["metrics"],
                historical_confusion=row["confusion"], absolute_tolerance=1e-12,
                synthetic_digest=synthetic(saved), saved_sha256=study.digest(path),
                saved_bytes=path.stat().st_size, validation_outputs_equal=True,
                training_counts=np.bincount(y).tolist(), validation_counts=np.bincount(vy).tolist(),
                passes=CFG.epochs, seconds=times, total_seconds=perf_counter() - start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        if args.verify_only:
            historical_row, _ = reference()
            print(synthetic(restore(destination(args.root), historical_row["state_sha256"])))
        else:
            print(json.dumps(run(args.root), allow_nan=False))
