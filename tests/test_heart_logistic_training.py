"""Synthetic numerical probes for the shared engine. No feature records."""
import json
import math
from time import perf_counter
import unittest
from unittest.mock import patch

import numpy as np
from sklearn.linear_model import SGDClassifier

from machine_learning.feature_engineering import diabetes, heart
from machine_learning.models import logistic
from machine_learning.models.config import HeartConfig
from machine_learning.models.serialization import dumps
from machine_learning.models.state import State


def probe(spec, epochs, nonzero):
    cfg = HeartConfig(seed=123, epochs=epochs, eta0=.01, alpha=.001)
    x = np.random.default_rng(17).uniform(-.5, .5, (5, spec.dimension)).astype(np.float32)
    y = np.array([0, 1, 0, 1, 1])
    initial = State.zero(spec, cfg)
    if nonzero:
        initial = State(spec, cfg, np.full((1, spec.dimension), .02), np.array([-.1]))
    original = dumps(initial)
    inputs = (x.copy(), y.copy())
    fits = []

    def capture(**settings):
        fits.append(SGDClassifier(**settings))
        return fits[-1]

    with patch.object(logistic, "SGDClassifier", side_effect=capture):
        start = perf_counter()
        result = logistic.train(spec, initial, x, y)
        duration = perf_counter() - start
    repeated = logistic.train(spec, initial, x, y)
    if dumps(result) != dumps(repeated) or dumps(initial) != original or len(fits) != epochs:
        raise AssertionError("Repeatability, initialization or fit count mismatch")
    for values, expected in zip((x, y), inputs, strict=True):
        np.testing.assert_array_equal(values, expected)
    coef, bias = initial.extract()
    w, b = coef[0], float(bias[0])
    errors = []
    for epoch, estimator in enumerate(fits):
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([123, 0, 0, epoch])))
        for i in rng.permutation(len(y)):
            row = x[i].astype(float)
            p = 1 / (1 + math.exp(-(float(w @ row) + b)))
            g = cfg.eta0 * (int(y[i]) - p)
            w = (1 - cfg.eta0 * cfg.alpha) * w + g * row
            b += g
        errors.append(float(np.max(np.abs(estimator.coef_[0] - w))))
        errors.append(abs(float(estimator.intercept_[0]) - b))
    actual_w, actual_b = result.extract()
    if np.array_equal(actual_w, coef) or np.array_equal(actual_b, bias):
        raise AssertionError("Parameters did not update")
    prob = logistic.probabilities(spec, result, x)
    expected = fits[-1].predict_proba(x.astype(float))
    return dict(width=spec.dimension, epochs=epochs, nonzero=nonzero, fit_seconds=duration,
                serialized_bytes=len(dumps(result)), max_parameter_error=max(errors),
                max_probability_error=float(np.max(np.abs(prob - expected))),
                counters=sorted({(int(f.n_iter_), float(f.t_)) for f in fits}))


def measurements():
    return [probe(spec, n, nz) for spec in (heart.MINIMAL, heart.EXPANDED)
            for n in (10, 50) for nz in (False, True)]


class HeartTraining(unittest.TestCase):
    def test_trajectory(self):
        for row in measurements():
            self.assertEqual(row["counters"], [(1, 6.0)])
            self.assertLessEqual(row["max_parameter_error"], 1e-13)
            self.assertLessEqual(row["max_probability_error"], 2e-15)

    def test_probabilities(self):
        for spec in (heart.MINIMAL, heart.EXPANDED):
            x = np.ones((2, spec.dimension), dtype=np.float32)
            x[0] *= -1
            zero = State.zero(spec, HeartConfig())
            np.testing.assert_array_equal(logistic.probabilities(spec, zero, x), np.full((2, 2), .5))
            np.testing.assert_array_equal(logistic.classify(spec, zero, x), [1, 1])
            state = State(spec, HeartConfig(), np.full((1, spec.dimension), 1000.), np.zeros(1))
            np.testing.assert_array_equal(logistic.probabilities(spec, state, x), [[1, 0], [0, 1]])
            for bad in (x[:, :-1], x.astype(float), x + np.nan, x * np.inf):
                with self.assertRaises(ValueError):
                    logistic.probabilities(spec, state, bad)
            with self.assertRaises(ValueError):
                logistic.probabilities(diabetes.MINIMAL, state, x)
            with self.assertRaises(ValueError):
                logistic.train(spec, state, x, np.ones(2, dtype=int))


if __name__ == "__main__":
    print(json.dumps(measurements(), allow_nan=False))
