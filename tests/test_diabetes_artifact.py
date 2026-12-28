import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from machine_learning.experiments import diabetes_artifact as a


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        self.state = a.State.zero(a.SPEC, a.CFG)
        self.data = a.serialization.dumps(self.state)
        self.sha = a.sha256(self.data).hexdigest()
        self.meta = a.identity(a.SPEC)
        self.policy = dict(feature_id=self.meta["feature_id"], grid="C", artifact_seed=42, weighted=False)
        self.selection = dict(**self.policy, config=a.study.settings(a.CFG), feature=self.meta,
                              assignment_sha256="fixture")
        self.row = dict(id=a.ID, feature_id=self.meta["feature_id"], grid="C", seed=42,
                        family="SGDClassifier", config=self.selection["config"], weights=None,
                        training=177891, validation=35579, parameter_bytes=168,
                        training_counts=[152645, 25246], validation_counts=[30529, 5050],
                        feature_sha256=self.meta["feature_sha256"], state_sha256=self.sha)
        self.evidence = dict(provisional=self.policy, conditions=[dict(primary=[self.row])],
                             environment={}, source_sha256="fixture", manifest_sha256="fixture",
                             assignment_sha256="fixture", eligibility="fixture", partition="fixture",
                             split_seed=42)

    def test_selection_policy(self):
        self.assertEqual(a.historical(self.selection, self.evidence), self.row)
        self.assertEqual((a.CFG.seed, a.CFG.eta0, a.CFG.alpha, a.CFG.epochs), (42, .01, .0001, 10))
        for change in (dict(artifact_seed=123), dict(weighted=True), dict(grid="B")):
            with self.assertRaises(ValueError):
                a.historical(self.selection | change, self.evidence)

    def test_unique(self):
        for rows in ([], [self.row, self.row], [self.row | dict(weights=[1, 2])]):
            with self.assertRaises(ValueError):
                a.historical(self.selection, self.evidence | dict(conditions=[dict(primary=rows)]))

    def test_paths_and_partitions(self):
        for root in (a.ROOT, Path("."), a.ROOT / ".."):
            with self.assertRaises(ValueError):
                a.destination(root)
        with self.assertRaises(ValueError):
            a.features(None, a.SPEC, "testing", [1, 1])

    def test_atomic_reuse_and_conflict(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            self.assertEqual(a.retain(root, self.data, self.sha), "created")
            path = a.destination(root)
            self.assertEqual(list(path.parent.iterdir()), [path])
            self.assertEqual(a.retain(root, self.data, self.sha), "reused")
            other = a.State(a.SPEC, a.CFG, np.ones((1, 20)), np.ones(1))
            with self.assertRaises(ValueError):
                a.retain(root, a.serialization.dumps(other), a.serialization.fingerprint(other))
            self.assertEqual(path.read_bytes(), self.data)
            self.assertEqual(a.synthetic(a.restore(path, self.sha)), a.synthetic(self.state))

    def test_integrity(self):
        for data, digest in ((self.data, "0"*64), (self.data + b" ", self.sha)):
            with self.assertRaises(ValueError):
                a.trusted(data, digest)
        with self.assertRaises(ValueError):
            a.serialization.loads(self.data, a.diabetes.MINIMAL)
        self.assertEqual(a.serialization.dumps(a.trusted(self.data, self.sha)), self.data)

    def test_metric_checks_and_manifest(self):
        scores = a.evaluate([0, 1], [.25, .75])
        a.verify_scores(scores, scores)
        for change in (dict(confusion=[[0, 1], [0, 1]]), dict(metrics=scores["metrics"] | dict(f1=.9))):
            with self.assertRaises(ValueError):
                a.verify_scores(scores, scores | change)
        result = a.manifest(self.row, self.evidence, scores, self.data)
        self.assertTrue(result["research_only"])
        self.assertEqual(result["artifact_sha256"], self.sha)
        self.assertFalse(Path(result["external_path"]).is_absolute())
        self.assertEqual(result["parameter_bytes"], 168)
        encoded = json.dumps(result, allow_nan=False)
        for key in ("coef", "predictions", "probabilities", "labels", "parameters"):
            self.assertNotIn(json.dumps(key), encoded)
