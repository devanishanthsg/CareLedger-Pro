"""Synthetic states, generated sources and immutable aggregate evidence only."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import numpy as np
import test_preprocessing_integration as fixtures
from test_diabetes_integration import historical_bytes, verify_sources

from machine_learning.experiments import readmission_artifact as a
from machine_learning.feature_engineering import diabetes, heart


class ReadmissionArtifacts(unittest.TestCase):
    def test_selection_and_history(self):
        raw, study = [historical_bytes(a.BASE, "docs/m06/readmission-"+name+".json")
                      for name in ("selection-lock", "cross-validation-results")]
        locked = a.selection(raw, study)
        self.assertEqual(raw, (a.DOCS/"readmission-selection-lock.json").read_bytes())
        self.assertEqual(study, (a.DOCS/"readmission-cross-validation-results.json").read_bytes())
        hashes = locked["provenance"]["sha256"]
        self.assertEqual(len(hashes), 23)
        verify_sources(hashes, a.BASE)
        for spec, key in zip(a.SPECS, ("R02", "R01"), strict=True):
            selected = locked["selections"][a.identity(spec)["feature_id"]]
            self.assertEqual(selected["id"], key)
            self.assertIsNone(selected["sample_weight"])
        for pair in ((raw+b" ", study), (raw, study+b" ")):
            with self.assertRaises(ValueError):
                a.selection(*pair)

    def test_authorized_views(self):
        f = fixtures.SyntheticWorkflow()
        self.addCleanup(f.doCleanups)
        f.setUp()
        session = a.VerifiedPartitions(f.root)
        with patch.object(session, "grouped_training", wraps=session.grouped_training) as grouped, \
                patch.object(session, "supervised", wraps=session.supervised) as ordinary:
            xs, y, groups = a.cv.extract(session)
            vs, vy = a.validation(session)
            binding = session.binding("readmission")
            grouped.assert_called_once_with(binding, a.SPECS[1].inputs)
            ordinary.assert_called_once_with(binding, "validation", a.SPECS[1].inputs)
        self.assertEqual((len(y), len(set(groups)), len(vy)), (10, 5, 2))
        for matrices, n in ((xs, 10), (vs, 2)):
            self.assertEqual([x.shape for x in matrices], [(n, 13), (n, 25)])
            np.testing.assert_array_equal(matrices[0], matrices[1][:, :13])

    def test_boundaries(self):
        session = Mock()
        for part in ("training", "testing", "all"):
            with self.assertRaises(ValueError):
                a.validation(session, part)
        session.supervised.assert_not_called()
        session.binding.return_value.counts = (10, 2, 2)
        session.supervised.return_value = iter(())
        with self.assertRaises(ValueError):
            a.validation(session)

        @contextmanager
        def incomplete(*args):
            yield iter(())
            raise ValueError("incomplete")

        session.grouped_training = incomplete
        with self.assertRaisesRegex(ValueError, "incomplete"):
            a.cv.extract(session)

    @staticmethod
    def fixture():
        def sample(n):
            return [np.zeros((n, s.dimension), np.float32) for s in a.SPECS], np.arange(n) % 2
        return sample(10), sample(6)

    def test_schedule(self):
        calls = []
        training, validation = self.fixture()

        def fit(spec, initial, x, y):
            self.assertIs(y, training[1])
            self.assertFalse(any(v.any() for v in initial.extract()))
            calls.append(initial.config.seed)
            return a.State(spec, initial.config, np.zeros((1, spec.dimension)), np.array([-1.]))

        with patch.object(a.logistic, "train", side_effect=fit), \
                patch.object(a, "DummyClassifier", wraps=a.DummyClassifier) as dummy, \
                patch.object(a.cv, "evaluate", wraps=a.cv.evaluate) as evaluate:
            result, records, proofs, payloads = a.experiment(training, validation)
        self.assertEqual(calls, [42, 123, 2026, 42]*2)
        self.assertEqual((dummy.call_count, evaluate.call_count, result["primary"], result["passes"]),
                         (2, 8, 6, 80))
        for call in evaluate.call_args_list:
            self.assertIs(call.args[0], validation[1])
        for spec, record, proof, raw in zip(a.SPECS, records, proofs, payloads, strict=True):
            self.assertEqual(record["config"]["seed"], 42)
            self.assertEqual(record["confusion"], [[3, 0], [3, 0]])
            self.assertIsNone(record["validation"]["precision"])
            self.assertEqual(a.serialization.dumps(a.serialization.loads(raw, spec)), raw)
            self.assertEqual(record["sha256"], proof["replica_sha256"])
            for wrong in (*[s for s in a.SPECS if s != spec], diabetes.EXPANDED, heart.MINIMAL):
                with self.assertRaises(ValueError):
                    a.serialization.loads(raw, wrong)

    def test_external_verification(self):
        _, records, _, payloads = a.experiment(*self.fixture())
        manifest = dict(base=a.BASE, lock_sha256=a.LOCK, artifact_seed=42, artifacts=records)
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for spec, record, raw in zip(a.SPECS, records, payloads, strict=True):
                a.publish(root, spec, raw, record["sha256"])
                with self.assertRaises(FileExistsError):
                    a.publish(root, spec, raw, record["sha256"])
            with patch.object(a, "VerifiedPartitions", side_effect=AssertionError), \
                    patch.object(a.logistic, "train", side_effect=AssertionError):
                self.assertEqual(len(a.verify(root, manifest)), 2)
                a.destination(root, spec).write_bytes(raw[:-1]+b"!")
                with self.assertRaises(ValueError):
                    a.verify(root, manifest)

    def test_paths(self):
        for root in (Path("."), a.ROOT, a.ROOT/".."):
            with self.assertRaises(ValueError):
                a.destination(root, a.SPECS[0])
