"""Runner isolation using small synthetic inputs only."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

import numpy as np

from machine_learning.experiments import diabetes_baseline as runner
from machine_learning.feature_engineering import diabetes


def synthetic(session, spec, part):
    labels = {"training": (0, 1, 0, 0), "validation": (1, 0, 1)}[part]
    for index, label in enumerate(labels):
        yield np.full(spec.dimension, index % 2, dtype=np.float32), label


class Baselines(unittest.TestCase):
    def test_budget_and_boundaries(self):
        with patch.object(diabetes, "supervised", side_effect=synthetic) as reader, \
                patch.object(runner, "train", wraps=runner.train) as trainer, \
                patch.object(runner, "evaluate", wraps=runner.evaluate) as scorer:
            results = [runner.condition(None, spec, {"training": [3, 1], "validation": [1, 2]})
                       for spec in (diabetes.MINIMAL, diabetes.EXPANDED)]
        self.assertEqual([c.args[2] for c in reader.call_args_list], ["training", "validation"] * 2)
        self.assertEqual(scorer.call_count, 10)
        for call in scorer.call_args_list:
            np.testing.assert_array_equal(call.args[0], [1, 0, 1])
        self.assertEqual(trainer.call_count, 6)
        self.assertEqual(len({id(c.args[1]) for c in trainer.call_args_list}), 6)
        for call in trainer.call_args_list:
            _, state, _, labels = call.args
            np.testing.assert_array_equal(labels, [0, 1, 0, 0])
            self.assertTrue(all(not a.any() for a in state.extract()))
            self.assertEqual(state.config, runner.Config(seed=state.config.seed))
        for result in results:
            runs = result["runs"]
            self.assertEqual([row["seed"] for row in runs], [None, None, 42, 123, 2026])
            self.assertEqual(runs[0]["constant_probabilities"], [1, 0])
            self.assertEqual(runs[1]["constant_probabilities"], [0.75, 0.25])
            self.assertEqual(runs[1]["confusion"], [[1, 0], [2, 0]])
            self.assertIn("sample_sd", result["seed_summary"]["average_precision"])
            self.assertEqual(len({r["id"] for r in runs}), 5)
            for row in runs:
                self.assertEqual(sum(row["predicted_counts"]), 3)
                self.assertEqual(row["training_counts"], [3, 1])
                self.assertEqual(row["validation_counts"], [1, 2])
                self.assertFalse({"coef", "intercept", "x", "y", "predictions", "probabilities"} & row.keys())
            json.dumps(result, allow_nan=False)

    def test_forbidden_partition_and_schema(self):
        with patch.object(diabetes, "supervised", side_effect=AssertionError):
            for part in ("testing", "all", "test"):
                with self.assertRaises(ValueError):
                    runner.features(None, diabetes.MINIMAL, part, [1, 1])
            with self.assertRaises(ValueError):
                runner.features(None, replace(diabetes.MINIMAL, version="9"), "training", [1, 1])

    def test_counts(self):
        with patch.object(diabetes, "supervised", side_effect=synthetic):
            for counts in ([2, 1], [3, 2], [1, 3]):
                with self.assertRaises(ValueError):
                    runner.features(None, diabetes.MINIMAL, "training", counts)

    def test_summary(self):
        rows = [dict(seed=seed, metrics=dict(example=value, missing=None))
                for seed, value in zip(runner.SEEDS, (0.1, 0.2, 0.3))]
        summary = runner.summarize(rows)
        self.assertAlmostEqual(summary["example"]["sample_sd"], 0.1)
        self.assertEqual(summary["example"]["mean"], 0.2)
        self.assertIsNone(summary["missing"]["mean"])
        with self.assertRaises(ValueError):
            runner.summarize(rows[::-1])
