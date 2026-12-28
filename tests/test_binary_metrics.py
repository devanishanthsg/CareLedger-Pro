"""Small synthetic evaluation cases only."""
import json
import unittest

from machine_learning.evaluation.binary_metrics import evaluate


class BinaryMetrics(unittest.TestCase):
    def test_known_matrix_and_threshold(self):
        result = evaluate([0, 0, 0, 1, 1], [0.1, 0.2, 0.5, 0.3, 0.9])
        self.assertEqual(result["confusion"], [[2, 1], [1, 1]])
        self.assertEqual(result["predicted_counts"], [3, 2])
        scores = result["metrics"]
        self.assertEqual(scores["accuracy"], 0.6)
        self.assertAlmostEqual(scores["balanced_accuracy"], (2 / 3 + 0.5) / 2)
        self.assertEqual(scores["precision"], 0.5)
        self.assertEqual(scores["recall"], 0.5)
        self.assertEqual(scores["f1"], 0.5)
        self.assertAlmostEqual(scores["roc_auc"], 5 / 6)
        self.assertAlmostEqual(scores["average_precision"], (1 + 2 / 3) / 2)

    def test_perfect(self):
        scores = evaluate([0, 1], [0, 1])["metrics"]
        for name, value in scores.items():
            self.assertEqual(value, 0 if name == "brier" else 1)

    def test_constant_priors(self):
        for p in (0.0, 0.25):
            result = evaluate([0, 0, 0, 1], [p] * 4)
            scores = result["metrics"]
            self.assertIsNone(scores["precision"])
            self.assertIn("precision", result["undefined"])
            self.assertEqual(scores["f1"], 0)
            self.assertEqual(scores["roc_auc"], 0.5)
            self.assertEqual(scores["average_precision"], 0.25)
            self.assertEqual(scores["trapezoidal_pr_auc"], 0.625)
            self.assertEqual(scores["brier"], (3 * p**2 + (1 - p)**2) / 4)

    def test_one_class(self):
        result = evaluate([0, 0], [0, 0])
        parsed = json.loads(json.dumps(result, allow_nan=False))
        for name in ("roc_auc", "average_precision", "balanced_accuracy", "f1", "recall"):
            self.assertIsNone(parsed["metrics"][name])
            self.assertTrue(parsed["undefined"][name])
        self.assertIsNone(evaluate([1], [1])["metrics"]["specificity"])

    def test_invalid(self):
        for labels, values in (([], []), ([[0]], [0]), ([0], [[0]]), ([1], []),
                               ([2], [1]), ([True], [0]), ([0], [float("nan")]),
                               ([0], [float("inf")]), ([1], [-0.1]), ([1], [1.1])):
            with self.assertRaises(ValueError):
                evaluate(labels, values)
