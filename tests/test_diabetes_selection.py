import json
import unittest
from unittest.mock import patch

import numpy as np

from machine_learning.experiments import diabetes_selection as s


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.meta = s.identity(s.SPECS[0])
        self.rows = [dict(grid=k, seed=seed, config=s.settings(s.config(k, seed)),
                          weights=None, training_counts=[3, 1], validation_counts=[1, 2],
                          feature_sha256=self.meta["feature_sha256"], feature_id=self.meta["feature_id"],
                          confusion=[[1, 0], [2, 0]], metrics=dict(average_precision=value))
                     for k in s.GRID for seed, value in zip(s.SEEDS, (.1, .2, .3))]
        ctx = patch.object(s, "COUNTS", dict(training=[3, 1], validation=[1, 2]))
        ctx.start()
        self.addCleanup(ctx.stop)

    def test_reject_incomplete_duplicate_or_incompatible(self):
        for rows in (self.rows[1:], self.rows[1:] + self.rows[1:2],
                     self.rows[1:] + [self.rows[0] | dict(feature_sha256="bad")]):
            with self.assertRaises(ValueError):
                s.aggregate(rows, self.meta)

    def test_ties(self):
        groups = s.aggregate(self.rows[::-1], self.meta)
        self.assertEqual(s.best(groups)["grid"], "A")
        self.assertEqual(s.best(groups[1:])["grid"], "B")
        self.assertEqual(s.best([groups[0] | dict(dimension=20), groups[3]])["grid"], "D")
        self.assertAlmostEqual(groups[0]["stats"]["average_precision"]["sample_sd"], .1)
        self.rows[-1]["metrics"]["average_precision"] += 1e-12
        self.assertEqual(s.best(s.aggregate(self.rows, self.meta))["grid"], "D")
        self.assertEqual(s.ARTIFACT_SEED, 42)

    def test_budget_and_output(self):
        def reader(session, spec, part):
            for i, y in enumerate({"training": [0, 1, 0, 0], "validation": [1, 0, 1]}[part]):
                yield np.full(spec.dimension, i, dtype=np.float32), y

        with patch.object(s.diabetes, "supervised", side_effect=reader) as stream, \
                patch.object(s, "fit", wraps=s.fit) as fit:
            result = s.condition(None, s.SPECS[0], {"runs": [{}, {}] + self.rows[:3]})
            self.assertEqual([c.args[2] for c in stream.call_args_list], ["training", "validation"])
            self.assertEqual([c.args[3] for c in fit.call_args_list[:9]], list("BBBCCCDDD"))
            self.assertEqual(fit.call_count, 12)
            self.assertEqual(len(result["primary"]), 12)
            for row in result["sensitivity"]:
                self.assertEqual(row["weights"], [2/3, 2])
                self.assertEqual(sum(b[0] for b in row["reliability"]), 3)
                self.assertFalse({"predictions", "sample_weight", "labels", "coef"} & row.keys())
            json.dumps(result, allow_nan=False)
            with self.assertRaises(ValueError):
                s.features(None, s.SPECS[0], "testing", [1, 2])

    def test_pairing(self):
        r = self.rows[0]
        w = r | dict(weights=[2/3, 2], confusion=[[0, 1], [1, 1]], metrics=dict(average_precision=.4))
        delta = s.compare(r, w)
        self.assertEqual((delta["fp"], delta["fn"]), (1, -1))
        self.assertAlmostEqual(delta["average_precision"], .3)
        with self.assertRaises(ValueError):
            s.compare(r, w | dict(config={}))
