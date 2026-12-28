"""Dense synthetic update checks. No retained model or external data."""
import math
import unittest

import numpy as np

from machine_learning.feature_engineering import readmission as r
from machine_learning.models import logistic, serialization
from machine_learning.models.config import ReadmissionConfig
from machine_learning.models.state import State


def reference(initial, x, y, weighted):
    cfg = initial.config
    coef, bias = initial.extract()
    w, b = coef[0], bias[0]
    for epoch in range(10):
        rng = np.random.Generator(np.random.PCG64([cfg.seed, 0, 0, epoch]))
        for index in rng.permutation(len(y)):
            row = x[index].astype(np.float64)
            p = 1 / (1 + math.exp(-(w @ row + b)))
            s = len(y)/(2 * np.count_nonzero(y == y[index])) if weighted else 1.
            step = cfg.eta0 * s * (y[index] - p)
            w = (1 - cfg.eta0 * cfg.alpha) * w + step * row
            b += step
    return w, b


class ReadmissionOptimization(unittest.TestCase):
    def test_invalid_weights(self):
        spec = r.MINIMAL
        x, y = np.eye(4, 13, dtype=np.float32), np.array([0, 1, 0, 0])
        s = logistic.balanced_weights(y)[y]
        for bad in (s[:-1], s[:, None], -s, s[::-1], s*np.nan, s*np.inf, s.astype(np.float32)):
            with self.assertRaises(ValueError):
                logistic.train(spec, State.zero(spec, ReadmissionConfig()), x, y, sample_weight=bad)

    def test_reference(self):
        self.probe()

    def probe(self):
        report = {}
        y = np.array([0, 1, 0, 0, 1, 0, 0, 0])
        np.testing.assert_array_equal(np.bincount(y), [6, 2])
        weights = logistic.balanced_weights(y)[y]
        self.assertTrue(np.isfinite(weights).all() and (weights > 0).all())
        for label in (0, 1):
            self.assertAlmostEqual(weights[y == label].sum(), 4.)
        for spec in (r.MINIMAL, r.EXPANDED):
            d = spec.dimension
            x = np.random.default_rng(62).uniform(-.5, .5, (8, d)).astype(np.float32)
            cfg = ReadmissionConfig(seed=123, eta0=.01, alpha=.001)
            initial = State(spec, cfg, np.linspace(-.1, .1, d)[None, :], np.array([.05]))
            before = serialization.dumps(initial)
            inputs = [v.copy() for v in (x, y, weights)]
            for arm, samples in (("unweighted", None), ("balanced", weights)):
                state = logistic.train(spec, initial, x, y, sample_weight=samples)
                self.assertEqual(state, logistic.train(spec, initial, x, y, sample_weight=samples))
                w, b = reference(initial, x, y, samples is not None)
                coef, bias = state.extract()
                actual = np.r_[coef[0], bias]
                expected = np.r_[w, b]
                np.testing.assert_allclose(actual, expected, atol=2e-15, rtol=0)
                p = logistic.probabilities(spec, state, x)
                self.assertTrue(np.isfinite(p).all())
                positive = 1/(1 + np.exp(-(x @ w + b)))
                np.testing.assert_allclose(p, np.column_stack((1-positive, positive)), atol=2e-15, rtol=0)
                self.assertEqual(serialization.dumps(initial), before)
                for source, copy in zip((x, y, weights), inputs, strict=True):
                    np.testing.assert_array_equal(source, copy)
                raw = serialization.dumps(state)
                restored = serialization.loads(raw, spec)
                self.assertEqual(restored, state)
                self.assertEqual(serialization.dumps(restored), raw)
                report[f"{d}_{arm}"] = dict(max_abs_error=float(np.max(np.abs(actual-expected))),
                                            serialized_bytes=len(raw))
        return report
