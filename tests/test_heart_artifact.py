"""Synthetic confirmation fixtures and published aggregate lock evidence only."""
from dataclasses import asdict
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import numpy as np

from machine_learning.experiments import heart_artifact as a


class HeartArtifacts(unittest.TestCase):
    def test_lock(self):
        raw = (a.DOCS / "heart-selection-lock.json").read_bytes()
        cv = (a.DOCS / "heart-cross-validation-results.json").read_bytes()
        self.assertEqual(a.selection(raw, cv)["grid"]["C08"], asdict(a.CONFIG))
        for pair in ((raw + b" ", cv), (raw, cv + b" ")):
            with self.assertRaises(ValueError):
                a.selection(*pair)
        self.assertEqual(asdict(a.CONFIG), dict(seed=42, eta0=.01, alpha=.001, epochs=50, threshold=.5))

    def test_access(self):
        session = Mock()
        for part in ("test", "testing", "all"):
            with self.assertRaises(ValueError):
                a.population(session, part)
        session.supervised.assert_not_called()
        keys = a.SPECS[1].inputs
        session.supervised.return_value = [(("1",)*len(keys), int(i >= 23)) for i in range(43)]
        matrices, labels = a.population(session, "validation")
        session.supervised.assert_called_once_with(session.binding.return_value, "validation", keys)
        self.assertEqual([m.shape for m in matrices], [(43, 6), (43, 18)])
        self.assertEqual(a.cv.counts(labels), [23, 20])
        session.supervised.return_value = session.supervised.return_value[:-1]
        with self.assertRaises(ValueError):
            a.population(session, "validation")

    def test_schedule(self):
        def fixture(n, negatives):
            return [np.zeros((n, d), np.float32) for d in (6, 18)], (np.arange(n) >= negatives).astype(int)

        def fake(spec, initial, x, y):
            self.assertFalse(any(v.any() for v in initial.extract()))
            self.assertEqual(len(y), 216)
            return a.State(spec, initial.config, np.zeros((1, spec.dimension)),
                           np.array([-1. if initial.config.seed == 42 else .1]))

        with patch.object(a.logistic, "train", side_effect=fake) as train, \
                patch.object(a, "DummyClassifier", wraps=a.DummyClassifier) as dummy, \
                patch.object(a.cv, "evaluate", wraps=a.cv.evaluate) as evaluate:
            result, records, proofs, payloads = a.experiment(fixture(216, 117), fixture(43, 23))
        self.assertEqual([c.args[1].config.seed for c in train.call_args_list], [42, 123, 2026, 42]*2)
        self.assertEqual((dummy.call_count, evaluate.call_count, result["passes"]), (2, 8, 400))
        for spec, raw, record, proof in zip(a.SPECS, payloads, records, proofs, strict=True):
            self.assertEqual(a.serialization.loads(raw, spec).config, a.CONFIG)
            self.assertEqual(record["sha256"], proof["replica_sha256"])
            self.assertEqual(record["confusion"], [[23, 0], [20, 0]])
            stats = result["contexts"][record["identity"]["feature_id"]]["summary"]
            self.assertEqual(stats["precision"]["defined"], 2)
            self.assertIsNone(record["validation"]["precision"])
        json.dumps(result, allow_nan=False)

    def test_verification_only(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            manifest = dict(lock_sha256=a.LOCK, config=asdict(a.CONFIG), artifacts=[])
            for spec in a.SPECS:
                state = a.State.zero(spec, a.CONFIG)
                raw = a.serialization.dumps(state)
                sha = a.digest(raw)
                a.publish(root, spec, raw, sha)
                with self.assertRaises(FileExistsError):
                    a.publish(root, spec, raw, sha)
                manifest["artifacts"].append(dict(path=a.relative(spec).as_posix(), identity=a.identity(spec),
                                                  bytes=len(raw), sha256=sha, synthetic_sha256=a.synthetic(spec, state)))
            with patch.object(a, "VerifiedPartitions", side_effect=AssertionError), \
                    patch.object(a.logistic, "train", side_effect=AssertionError):
                self.assertEqual(len(a.verify(root, manifest)), 2)
            path = a.destination(root, a.SPECS[0])
            with self.assertRaises(ValueError):
                a.serialization.loads(path.read_bytes(), a.SPECS[1])
            path.write_bytes(b"x" + path.read_bytes()[1:])
            with self.assertRaises(ValueError):
                a.verify(root, manifest)

    def test_paths(self):
        for root in (a.ROOT, Path("."), a.ROOT / ".."):
            with self.assertRaises(ValueError):
                a.destination(root, a.SPECS[0])
