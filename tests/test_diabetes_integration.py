"""Synthetic states and committed aggregate records only. No external data root."""
from hashlib import sha256
import json
import re
import subprocess
import unittest
from unittest.mock import patch

import numpy as np

from machine_learning.experiments import diabetes_artifact as a

s = a.study
ARTIFACT_REVISION = "283061911affac7c3c4224dd1cf14ba0acf5dff0"


def historical_bytes(revision, path):
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Expected a full commit ID")
    return subprocess.run(
        ["git", "--no-replace-objects", "show", f"{revision}:{path}"],
        cwd=a.ROOT, capture_output=True, check=True,
    ).stdout


def verify_sources(expected, revision=ARTIFACT_REVISION):
    for path, digest in expected.items():
        if sha256(historical_bytes(revision, path)).hexdigest() != digest:
            raise ValueError(f"Historical source mismatch for {path}")


def read(name):
    return json.loads((a.DOCS / "m04" / (name + ".json")).read_bytes())


class DiabetesIntegration(unittest.TestCase):
    def test_registry_and_inference(self):
        for spec, dim, digest in zip(s.SPECS, (14, 20), (
                "b38a4091ee008c81723a784045f61bad671c4bfbf176f6289cafa0be08a1c899",
                "153ceca8b0ec2aa7922debfb67a74567d15b63e37fc47a3b11bcfc4255c1c8bb"), strict=True):
            meta = a.identity(spec)
            self.assertEqual((meta["dimension"], meta["feature_sha256"]), (dim, digest))
            self.assertEqual((meta["classes"], meta["dtype"], str(spec.dtype)), ([0, 1], "float64", "float32"))
            state = a.State(spec, a.CFG, np.ones((1, dim)), np.zeros(1))
            data = a.serialization.dumps(state)
            restored = a.serialization.loads(data, spec)
            self.assertEqual(a.serialization.dumps(restored), data)
            x = np.zeros((3, dim), dtype=np.float32)
            x[:, 0] = [-1, 0, 1]
            np.testing.assert_array_equal(a.logistic.classify(spec, restored, x), [0, 1, 1])
            np.testing.assert_allclose(a.logistic.probabilities(spec, restored, x)[:, 1],
                                       1 / (1 + np.exp(-x[:, 0].astype(float))))
            with self.assertRaises(ValueError):
                a.trusted(data + b" ", a.serialization.fingerprint(state))
            with self.assertRaises(ValueError):
                a.serialization.loads(data, s.SPECS[dim == 14])

    def test_no_testing_access(self):
        with patch.object(a.diabetes, "supervised", side_effect=AssertionError) as reader:
            with self.assertRaises(ValueError):
                a.features(None, a.SPEC, "testing", [1, 1])
            reader.assert_not_called()

    def test_experiment_accounting(self):
        old = s.prior()
        selected, study = a.reference()
        runs, groups = [], []
        for spec, before, after in zip(s.SPECS, old["conditions"], study["conditions"], strict=True):
            meta = a.identity(spec)
            self.assertEqual(after["feature"], meta)
            dummy = before["runs"][:2]
            self.assertEqual([r["strategy"] for r in dummy], ["most_frequent", "prior"])
            primary, weighted = after["primary"], after["sensitivity"]
            self.assertEqual(primary[:3], [r | dict(grid="A", weights=None) for r in before["runs"][2:]])
            computed = s.aggregate(primary, meta)
            self.assertEqual(computed, after["groups"])
            groups.extend(computed)
            self.assertEqual(s.best(computed)["grid"], after["selected"])
            self.assertEqual(after["selected"], "C")
            self.assertEqual(s.summarize(weighted), after["weighted_stats"])
            for w in weighted:
                self.assertEqual(w["weights"], [177891 / 305290, 177891 / 50492])
                match, = [r for r in primary if r["grid"] == "C" and r["seed"] == w["seed"]]
                self.assertEqual(w["delta"], s.compare(match, w))
            for row in primary + weighted:
                self.assertRegex(row["state_sha256"], "^[a-f0-9]{64}$")
                self.assertEqual(row["parameter_bytes"], (spec.dimension + 1) * 8)
                self.assertLessEqual(row["serialized_bytes"], 16384)
            runs.extend(dummy + primary + weighted)
        winner = s.best(groups)
        self.assertEqual((winner["feature_id"], winner["grid"]), (selected["feature_id"], selected["grid"]))
        self.assertEqual(len(runs), 34)
        self.assertEqual(len({r["id"] for r in runs}), 34)
        self.assertEqual(sum(r["config"].get("epochs", 0) for r in runs) +
                         read("artifact-reproducibility-verification")["passes"], 310)
        for row in runs:
            self.assertEqual((row["training"], row["validation"]), (177891, 35579))
            self.assertEqual(row["training_counts"], [152645, 25246])
            self.assertEqual(row["validation_counts"], [30529, 5050])
            (tn, fp), (fn, tp) = row["confusion"]
            self.assertEqual([tn + fp, fn + tp], [30529, 5050])
            recall, specificity = tp / 5050, tn / 30529
            expected = dict(accuracy=(tn + tp) / 35579, recall=recall, specificity=specificity,
                            balanced_accuracy=(recall + specificity) / 2, f1=2 * tp / (2 * tp + fp + fn),
                            precision=tp / (tp + fp) if tp + fp else None)
            for key, value in expected.items():
                self.assertEqual(value, row["metrics"][key])

    def test_provenance(self):
        row, study = a.reference()
        m = read("model-artifact-manifest")
        v = read("artifact-reproducibility-verification")
        plan = read("model-training-plan")["frozen"]
        self.assertEqual([plan["counts"][k]["records"] for k in ("training", "validation", "testing")],
                         [177891, 35579, 35579])
        for key in ("assignment_sha256", "manifest_sha256", "split_seed", "partition", "eligibility"):
            self.assertEqual(m[key], plan[key])
            self.assertEqual(m[key], study[key])
        self.assertEqual(m, json.loads(historical_bytes(
            ARTIFACT_REVISION, "docs/m04/model-artifact-manifest.json")))
        verify_sources(m["code_sha256"])
        self.assertEqual(m["evidence_sha256"], a.PINS)
        self.assertEqual(m["feature"], a.identity(a.SPEC))
        self.assertEqual(m["config"], row["config"])
        self.assertEqual(m["environment"], study["environment"])
        self.assertFalse(m["weighted"])
        self.assertEqual(m["historical_id"], row["id"])
        self.assertEqual({row["state_sha256"], m["historical_state_sha256"], m["artifact_sha256"],
                          v["saved_sha256"], v["reproduced_sha256"]},
                         {"2831f38ca526eb603948a463f95a6e0e6c1328daba5cd3f0cd824d053d6f0abb"})
        self.assertEqual({row["serialized_bytes"], v["saved_bytes"], m["serialized_bytes"]}, {798})
        self.assertEqual(row["confusion"], [[29987, 542], [4605, 445]])
        for key in ("metrics", "confusion"):
            self.assertEqual(row[key], m[key])
            self.assertEqual(row[key], v["historical_" + key])
            self.assertEqual(row[key], v["reproduced_" + key])
        self.assertFalse(v["testing_evaluated"])

    def test_historical_failures(self):
        path = "machine_learning/models/state.py"
        with self.assertRaisesRegex(ValueError, "Historical source mismatch"):
            verify_sources({path: "0" * 64})
        with self.assertRaises(ValueError):
            historical_bytes("HEAD", path)
        with self.assertRaises(subprocess.CalledProcessError):
            historical_bytes("0" * 40, path)
        with self.assertRaises(subprocess.CalledProcessError):
            historical_bytes(ARTIFACT_REVISION, "missing-file.py")
