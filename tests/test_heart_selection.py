"""Entirely synthetic schedule, fixtures and estimator doubles."""
import json
import unittest
from unittest.mock import Mock, patch

import numpy as np

from machine_learning.experiments import heart_selection as hs


class Selection(unittest.TestCase):
    def setUp(self):
        self.y = np.array([0]*117 + [1]*99)
        self.x = np.zeros((216, 18), dtype=np.float32)
        self.x[:, 0] = np.arange(216)

    def test_grid(self):
        self.assertEqual(list(hs.GRID), [f"C{i:02}" for i in range(1, 9)])
        self.assertEqual([(c.eta0, c.alpha, c.epochs, c.seed) for c in hs.GRID.values()],
                         [(r, a, e, 42) for r in (.001, .01) for a in (.0001, .001) for e in (10, 50)])

    def test_schedule(self):
        first = hs.schedule(self.y)
        self.assertEqual(len(first), 5)
        for (t, h), (t2, h2) in zip(first, hs.schedule(self.y), strict=True):
            np.testing.assert_array_equal(t, t2)
            np.testing.assert_array_equal(h, h2)
            self.assertFalse(set(t) & set(h))
            self.assertIn(sum(self.y[h]), (19, 20))
            self.assertIn(len(t), (172, 173))
        self.assertEqual(sorted(i for _, h in first for i in h), list(range(216)))

    def test_alignment(self):
        session = Mock()
        for forbidden in ("validation", "testing", "all"):
            with self.assertRaises(ValueError):
                hs.aligned(session, forbidden)
        session.supervised.assert_not_called()
        keys = hs.heart.EXPANDED.inputs
        session.supervised.return_value = [(("1",)*len(keys), int(y)) for y in self.y]
        matrices, labels = hs.aligned(session)
        session.supervised.assert_called_once_with(session.binding.return_value, "training", keys)
        self.assertEqual([x.shape for x in matrices], [(216, 6), (216, 18)])
        np.testing.assert_array_equal(labels, self.y)
        with self.assertRaises(ValueError):
            hs.experiment([self.x[::-1, :6], self.x], self.y)
        session.supervised.return_value = session.supervised.return_value[:-1]
        with self.assertRaises(ValueError):
            hs.aligned(session)

    def test_probabilities(self):
        p = np.array([[.8, .2]])
        np.testing.assert_array_equal(hs.positive(p, [0, 1], 1), [.2])
        for matrix, order in ((p, [1, 0]), (p*2, [0, 1]), (p[:, :1], [0, 1])):
            with self.assertRaises(ValueError):
                hs.positive(matrix, order, 1)

    def test_stats(self):
        rows = [dict(metrics=dict(average_precision=i/10, precision=None)) for i in range(5)]
        stats = hs.summarize(rows)
        self.assertEqual(stats["precision"]["defined"], 0)
        self.assertIsNone(stats["precision"]["mean"])
        self.assertAlmostEqual(stats["average_precision"]["sample_sd"], np.sqrt(.025))
        rows[0]["metrics"]["average_precision"] = None
        with self.assertRaises(ValueError):
            hs.summarize(rows)

    def test_control_flow(self):
        def predict(spec, state, x):
            return np.tile([.6, .4], (len(x), 1))

        with patch.object(hs, "train", side_effect=lambda s, initial, x, y: initial) as trainer, \
                patch.object(hs, "probabilities", side_effect=predict), \
                patch.object(hs, "DummyClassifier", wraps=hs.DummyClassifier) as dummy:
            result = hs.experiment([self.x[:, :6], self.x], self.y)
        self.assertEqual((trainer.call_count, dummy.call_count), (80, 10))
        states = [c.args[1] for c in trainer.call_args_list]
        self.assertEqual(len({id(s) for s in states}), 80)
        self.assertTrue(all(not v.any() for s in states for v in s.extract()))
        self.assertEqual(result["totals"]["passes"], 2400)
        self.assertEqual(result["references"]["prior"]["summary"]["precision"]["defined"], 0)
        result["provenance"] = {}
        minimal, expanded = result["contexts"].values()
        self.assertEqual(hs.select(minimal)["candidate"], "C03")
        expanded["C08"]["summary"]["average_precision"]["mean"] = np.nextafter(.9, 1.)
        expanded["C01"]["summary"]["average_precision"]["mean"] = .9
        locked = hs.lock(result)
        self.assertEqual([v["candidate"] for v in locked["selections"].values()], ["C03", "C08"])
        self.assertEqual(json.loads(json.dumps(locked, allow_nan=False)), locked)

        def safe(node):
            if isinstance(node, dict):
                self.assertFalse({"indices", "labels", "probabilities", "predictions", "coef"} & node.keys())
                for v in node.values():
                    safe(v)
            elif isinstance(node, list):
                self.assertLessEqual(len(node), 5)
                for v in node:
                    safe(v)
        safe(result)
        del minimal["C01"]
        with self.assertRaises(ValueError):
            hs.lock(result)
