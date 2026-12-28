"""Published aggregates and synthetic states only. No dataset or retained artifact access."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from machine_learning.experiments import diabetes_artifact as diabetes
from machine_learning.experiments import heart_artifact as a
from tests.test_diabetes_integration import historical_bytes, verify_sources


def read(name):
    return json.loads((a.DOCS / (name + ".json")).read_bytes())


AUDIT = read("integrated-verification")
REV = AUDIT["revisions"]
CV = read("heart-cross-validation-results")
RESULT = read("heart-validation-results")
MODEL = read("model-artifact-manifest")
PROOF = read("artifact-reproducibility-verification")


class HeartIntegration(unittest.TestCase):
    def test_publications(self):
        for name, digest in AUDIT["published_sha256"].items():
            stage = "selection" if name.startswith(("heart-selection", "heart-cross")) else "confirmation"
            original = historical_bytes(REV[stage], "docs/m05/" + name)
            self.assertEqual(a.digest(original), digest)
            self.assertEqual((a.DOCS / name).read_bytes(), original)

    def test_historical_sources(self):
        previous = historical_bytes(REV["diabetes"], "docs/m04/model-artifact-manifest.json")
        extension = json.loads(historical_bytes(
            REV["compatibility"], "docs/m05/synthetic-training-verification.json"))
        self.assertEqual(a.digest(previous), extension["historical_m04"]["manifest_sha256"])
        inventories = dict(diabetes=json.loads(previous)["code_sha256"],
                           compatibility=extension["m05_source_sha256"],
                           selection=CV["provenance"]["sha256"], confirmation=MODEL["source_sha256"])
        self.assertEqual([len(h) for h in inventories.values()], [10, 8, 13, 16])
        for key, inventory in inventories.items():
            verify_sources(inventory, REV[key])

    def test_missing_or_changed_source(self):
        with self.assertRaises(subprocess.CalledProcessError):
            verify_sources({"machine_learning/missing_m05.py": "0"*64}, REV["confirmation"])
        with self.assertRaises(ValueError):
            verify_sources({"machine_learning/experiments/heart_artifact.py": "0"*64}, REV["confirmation"])

    def test_partition_evidence(self):
        raw = (a.ROOT / "docs/m02/partition-manifest.json").read_bytes()
        self.assertEqual(a.digest(raw), AUDIT["manifest_sha256"])
        doc = json.loads(raw)
        heart = doc["studies"]["heart"]
        frozen = MODEL["frozen"]
        self.assertEqual((doc["eligibility"], doc["version"], doc["seed"]), ("M02-04.1", "M02-05.1", 42))
        self.assertEqual(doc["source_sha256"]["heart"], AUDIT["source_sha256"])
        self.assertEqual(heart["assignment_sha256"], AUDIT["assignment_recorded"])
        self.assertEqual(frozen["assignment_sha256"], heart["assignment_sha256"])
        self.assertEqual(heart["partitions"], frozen["counts"])
        self.assertEqual(heart["eligible"], 303)
        for key, counts in dict(training=[117, 99], validation=[23, 20], testing=[24, 20]).items():
            group = heart["partitions"][key]
            self.assertEqual([group["negative"], group["positive"]], counts)
            self.assertEqual(group["records"], sum(counts))

    def reconcile(self, row, counts):
        (tn, fp), (fn, tp) = row["confusion"]
        neg, pos = counts
        self.assertEqual([tn + fp, fn + tp], counts)
        self.assertEqual(row["n"], neg + pos)
        self.assertEqual(row["predicted_counts"], [tn + fn, fp + tp])
        expected = dict(accuracy=(tn + tp)/(neg + pos), recall=tp/pos, specificity=tn/neg,
                        balanced_accuracy=(tp/pos + tn/neg)/2, f1=2*tp/(2*tp + fp + fn))
        if tp + fp:
            expected["precision"] = tp/(tp + fp)
        else:
            self.assertIsNone(row["metrics"]["precision"])
            self.assertIn("precision", row["undefined"])
        for key, value in expected.items():
            self.assertAlmostEqual(row["metrics"][key], value, delta=1e-12)

    def test_locked_selection_and_folds(self):
        provenance = a.selection((a.DOCS / "heart-selection-lock.json").read_bytes(),
                                 (a.DOCS / "heart-cross-validation-results.json").read_bytes())
        self.assertIsNone(provenance["sample_weight"])
        groups = [g for candidates in CV["contexts"].values() for g in candidates.values()]
        for group in groups + list(CV["references"].values()):
            self.assertEqual(group["summary"], a.cv.summarize(group["folds"]))
            for row, fold in zip(group["folds"], CV["folds"], strict=True):
                self.assertEqual(row["fold"], fold["fold"])
                self.reconcile(row, fold["held_out"])

    def test_fixed_validation(self):
        self.assertEqual(set(RESULT["references"]), {"prior", "most_frequent"})
        for ref in RESULT["references"].values():
            self.reconcile(ref, [23, 20])
        for group in RESULT["contexts"].values():
            rows = group["runs"]
            self.assertEqual([r["seed"] for r in rows], [42, 123, 2026])
            for row in rows:
                self.reconcile(row, [23, 20])
            self.assertEqual(group["summary"], a.summary(rows))
        self.assertIs(PROOF["reserved_evaluated"], False)

    def test_retention(self):
        self.assertEqual((MODEL["grid"], MODEL["artifact_seed"], MODEL["config"]), ("C08", 42, asdict(a.CONFIG)))
        self.assertEqual(PROOF["reproductions"], MODEL["reproduction"])
        for spec, item, pin, replica in zip(a.SPECS, MODEL["artifacts"], AUDIT["heart"],
                                             MODEL["reproduction"], strict=True):
            self.assertEqual(item["identity"], a.identity(spec))
            self.assertEqual({k: item[k] for k in pin}, pin)
            name = item["identity"]["feature_id"]
            first = RESULT["contexts"][name]["runs"][0]
            self.assertEqual(item["validation"], first["metrics"])
            self.assertEqual(item["confusion"], first["confusion"])
            self.assertEqual(PROOF["verified"][name], item["synthetic_sha256"])
            self.assertEqual((replica["context"], replica["replica_sha256"]), (name, item["sha256"]))
            for key in ("identical_bytes", "identical_parameters", "synthetic_match"):
                self.assertIs(replica[key], True)

    def test_budget(self):
        fits = [a.cv.GRID[k].epochs for groups in CV["contexts"].values()
                for k, group in groups.items() for _ in group["folds"]]
        dummy = sum(len(g["folds"]) for g in CV["references"].values())
        self.assertEqual(CV["totals"], dict(primary=len(fits), baseline=dummy, passes=sum(fits)))
        primary = sum(len(g["runs"]) for g in RESULT["contexts"].values())
        repeated = len(PROOF["reproductions"])
        self.assertEqual((primary, repeated, RESULT["primary"]), (6, 2, 6))
        passes = (primary + repeated)*a.CONFIG.epochs
        self.assertEqual(RESULT["passes"], passes)
        self.assertEqual((len(fits)+primary+repeated, dummy+len(RESULT["references"]), sum(fits)+passes),
                         (88, 12, 2800))

    def test_synthetic_isolation(self):
        with TemporaryDirectory() as tmp, patch.object(a, "VerifiedPartitions", side_effect=AssertionError), \
                patch.object(a.logistic, "train", side_effect=AssertionError), \
                patch.object(a, "population", side_effect=AssertionError):
            root = Path(tmp).resolve()
            items = []
            for spec in a.SPECS:
                state = a.State.zero(spec, a.CONFIG)
                raw = a.serialization.dumps(state)
                digest = a.serialization.fingerprint(state)
                self.assertEqual(digest, a.digest(raw))
                self.assertEqual(a.serialization.dumps(a.serialization.loads(raw, spec)), raw)
                for wrong in (diabetes.SPEC, *[s for s in a.SPECS if s != spec]):
                    with self.assertRaises(ValueError):
                        a.serialization.loads(raw, wrong)
                with self.assertRaises(ValueError):
                    a.serialization.loads(raw + b" ", spec)
                a.publish(root, spec, raw, digest)
                items.append(dict(identity=a.identity(spec), path=a.relative(spec).as_posix(),
                                  bytes=len(raw), sha256=digest, synthetic_sha256=a.synthetic(spec, state)))
            manifest = dict(lock_sha256=a.LOCK, config=asdict(a.CONFIG), artifacts=items)
            self.assertEqual(len(a.verify(root, manifest)), 2)
            path = a.destination(root, spec)
            path.write_bytes(raw[:-1] + b"!")
            with self.assertRaises(ValueError):
                a.verify(root, manifest)
