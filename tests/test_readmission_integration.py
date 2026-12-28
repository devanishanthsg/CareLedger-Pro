"""Frozen aggregate evidence and temporary synthetic payloads only."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from machine_learning.experiments import readmission_artifact as a
from test_diabetes_integration import historical_bytes, verify_sources

REV = "39207434f6ed31f2f64739a6d991f9354d122ef0"


def read(name):
    return json.loads((a.DOCS / name).read_bytes())


def reconcile(row):
    (tn, fp), (fn, tp) = row["confusion"]
    a.check(all(type(v) is int and v >= 0 for v in (tn, fp, fn, tp)))
    a.check((tn + fp, fn + tp, row["n"]) == (11521, 1436, 12957))
    a.check(row["predicted_counts"] == [tn + fn, tp + fp])
    recall, specificity = tp/1436, tn/11521
    expected = dict(accuracy=(tp + tn)/12957, recall=recall, specificity=specificity,
                    f1=2*tp/(2*tp + fp + fn), balanced_accuracy=(recall + specificity)/2)
    if tp + fp:
        expected["precision"] = tp/(tp + fp)
    else:
        a.check(row["metrics"]["precision"] is None and row["undefined"]["precision"] == "no predicted positives")
    for key, value in expected.items():
        a.check(abs(row["metrics"][key] - value) <= 1e-12)
    for key in ("roc_auc", "average_precision", "trapezoidal_pr_auc", "brier"):
        a.check(0 <= row["metrics"][key] <= 1)


def check_record(record, spec):
    a.check(record["identity"] == a.identity(spec))
    a.check(record["shapes"] == [[1, spec.dimension], [1]])
    a.check(record["raw_bytes"] == (spec.dimension + 1)*8)


class ReadmissionIntegration(unittest.TestCase):
    def test_publication(self):
        audit = read("integrated-verification-evidence.json")
        self.assertEqual(audit["base"], REV)
        for name, expected in audit["task04_files"].items():
            raw = historical_bytes(REV, "docs/m06/" + name)
            self.assertEqual(a.digest(raw), expected)
            self.assertEqual((a.DOCS / name).read_bytes(), raw)
        inventory = read(a.OUTPUTS[1])["source_sha256"]
        self.assertEqual(len(inventory), 27)
        verify_sources(inventory, REV)
        with self.assertRaises(ValueError):
            verify_sources({"machine_learning/experiments/readmission_artifact.py": "0"*64}, REV)

    def test_retention_and_metrics(self):
        results, manifest, proof = map(read, a.OUTPUTS)
        self.assertEqual(manifest["artifact_seed"], 42)
        self.assertFalse(proof["reserved_evaluated"])
        self.assertEqual(proof["reproductions"], manifest["reproduction"])
        for row in results["references"].values():
            reconcile(row)
        for spec, record, replica in zip(a.SPECS, manifest["artifacts"], proof["reproductions"], strict=True):
            check_record(record, spec)
            name = record["identity"]["feature_id"]
            group = results["contexts"][name]
            runs = group["runs"]
            self.assertEqual([x["seed"] for x in runs], [42, 123, 2026])
            for row in runs:
                reconcile(row)
            self.assertEqual(group["summary"], a.summary(runs))
            self.assertEqual(record["validation"], runs[0]["metrics"])
            self.assertEqual(record["confusion"], runs[0]["confusion"])
            self.assertEqual(record["confusion"], [[11519, 2], [1431, 5]])
            self.assertEqual(record["config"], manifest["selections"][name]["config"])
            self.assertEqual(record["sha256"], replica["replica_sha256"])
            self.assertEqual(record["synthetic_sha256"], proof["verified"][name])

    def test_invalid_evidence(self):
        results = read(a.OUTPUTS[0])
        for key in ("count", "recall", "precision"):
            row = deepcopy(results["references"]["prior"])
            if key == "count":
                row["confusion"][0][0] -= 1
            else:
                row["metrics"][key] = 0 if key == "precision" else .5
            with self.assertRaises(ValueError):
                reconcile(row)
        record = read(a.OUTPUTS[1])["artifacts"][0]
        for wrong in (dict(record, shapes=[[1, 25], [1]]), dict(record, identity=a.identity(a.SPECS[1]))):
            with self.assertRaises(ValueError):
                check_record(wrong, a.SPECS[0])

    def test_partition_and_budget(self):
        manifest = read(a.OUTPUTS[1])
        raw = (a.ROOT / "docs/m02/partition-manifest.json").read_bytes()
        self.assertEqual(a.digest(raw), manifest["manifest_sha256"])
        frozen = json.loads(raw)
        self.assertEqual((frozen["eligibility"], frozen["version"], frozen["seed"]), ("M02-04.1", "M02-05.1", 42))
        study = frozen["studies"]["readmission"]
        self.assertEqual(study["assignment_sha256"], manifest["assignment_sha256"])
        self.assertEqual(study["partitions"], manifest["counts"])
        self.assertEqual(study["patient_overlaps"], manifest["patient_overlaps"])
        self.assertFalse(any(study["patient_overlaps"].values()))
        cv = read("readmission-cross-validation-results.json")
        result = read(a.OUTPUTS[0])
        primary = sum(len(c["folds"]) for groups in cv["contexts"].values() for c in groups.values())
        sensitivity = sum(len(c["weighted"]["folds"]) for c in cv["sensitivity"].values())
        refs = sum(len(c["folds"]) for c in cv["references"].values())
        self.assertEqual((primary, sensitivity, refs), (24, 6, 6))
        fixed = sum(len(c["runs"]) for c in result["contexts"].values())
        repeats = len(manifest["reproduction"])
        self.assertEqual((fixed, repeats, len(result["references"])), (6, 2, 2))
        self.assertEqual((cv["totals"]["passes"], result["passes"]), ((primary+sensitivity)*10, (fixed+repeats)*10))

    def test_missing_artifact_fails_closed(self):
        with TemporaryDirectory() as temp, patch.object(a, "VerifiedPartitions", side_effect=AssertionError), \
                patch.object(a.logistic, "train", side_effect=AssertionError), \
                patch.object(a.cv, "evaluate", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                a.verify(Path(temp).resolve(), read(a.OUTPUTS[1]))
