"""Deterministic synthetic numerical examples only. Run as a module for evidence."""
import json
import math
from time import perf_counter
import unittest
from unittest.mock import patch

import numpy as np
from sklearn.linear_model import SGDClassifier
from threadpoolctl import threadpool_limits

from machine_learning.feature_engineering.diabetes import MINIMAL, EXPANDED
from machine_learning.models.config import Config
from machine_learning.models.logistic import classify, epoch_order, probabilities, train
from machine_learning.models.serialization import dumps, loads, fingerprint
from machine_learning.models.state import State


ATOL = 2e-15


def fixture(spec, config, nonzero=True):
    x = np.zeros((4, spec.dimension), dtype=np.float32)
    x[:, :2] = [[1, 0], [0, 2], [-1, 1], [2, -1]]
    y = np.array([0, 1, 1, 0])
    state = State.zero(spec, config)
    if nonzero:
        w, b = state.extract()
        w[0, [0, 1, -1]] = [0.25, -0.125, 0.375]
        b[0] = -0.25
        state = State(spec, config, w, b)
    return x, y, state


def analytical(initial, x, y, order):
    w, b = initial.extract()
    config = initial.config
    for index in order:
        row = x[index].astype(float)
        z = sum(a * v for a, v in zip(w[0], row)) + b[0]
        step = config.eta0 * (y[index] - 1 / (1 + math.exp(-z)))
        w *= 1 - config.eta0 * config.alpha
        w[0] += step * row
        b[0] += step
    return w, b


def errors(actual, expected):
    return [float(np.max(np.abs(a - b))) for a, b in zip(actual, expected, strict=True)]


def reference(initial, x, y, order):
    w, b = initial.extract()
    with threadpool_limits(limits=1):
        return SGDClassifier(**initial.config.settings()).fit(
            x[order].astype(float), y[order], coef_init=w, intercept_init=b)


def measure(spec, nonzero, epochs):
    config = Config(epochs=epochs)
    x, y, initial = fixture(spec, config, nonzero)
    orders = [epoch_order(config, k, len(x)) for k in range(epochs)]
    order = np.concatenate(orders)
    start = perf_counter()
    result = train(spec, initial, x, y)
    duration = perf_counter() - start
    ref = reference(initial, x, y, order)
    params = result.extract()
    observed = probabilities(spec, result, x)
    error = float(np.max(np.abs(observed - ref.predict_proba(x.astype(float)))))
    data = dumps(result)
    return dict(nonzero=nonzero, epochs=epochs, seconds=duration,
                analytic_max_abs=errors(params, analytical(initial, x, y, order)),
                uninterrupted_max_abs=errors(params, (ref.coef_, ref.intercept_)),
                probability_max_abs=error, classes=ref.classes_.tolist(),
                shapes=[a.shape for a in params], array_bytes=[a.nbytes for a in params],
                uninterrupted_t=ref.t_, uninterrupted_iterations=int(ref.n_iter_),
                exact_roundtrip=loads(data, spec) == result, serialized_bytes=len(data),
                exact_repeat=fingerprint(result) == fingerprint(train(spec, initial, x, y)))


class Optimization(unittest.TestCase):
    def test_restoration_and_continuation(self):
        for spec in (MINIMAL, EXPANDED):
            for nonzero in (False, True):
                for epochs in (1, 3):
                    row = measure(spec, nonzero, epochs)
                    self.assertEqual(row["classes"], [0, 1])
                    self.assertEqual(row["shapes"], [(1, spec.dimension), (1,)])
                    self.assertEqual(row["uninterrupted_t"], epochs * 4 + 1)
                    self.assertTrue(row["exact_roundtrip"] and row["exact_repeat"])
                    for key in ("analytic_max_abs", "uninterrupted_max_abs"):
                        self.assertLessEqual(max(row[key]), ATOL)
                    self.assertLessEqual(row["probability_max_abs"], ATOL)

    def test_restored_components_independently(self):
        x, y, start = fixture(MINIMAL, Config(epochs=1))
        w, b = start.extract()
        for weights, bias in ((w, b * 0), (w * 0, b)):
            initial = State(MINIMAL, start.config, weights, bias)
            out = train(MINIMAL, initial, x, y)
            expected = analytical(initial, x, y, epoch_order(start.config, 0, len(x)))
            self.assertLessEqual(max(errors(out.extract(), expected)), ATOL)
            self.assertNotEqual(out, initial)

    def test_counters_and_shapes(self):
        x, y, initial = fixture(EXPANDED, Config(epochs=3))
        observations = []

        def record(estimator, *args, **kwargs):
            fitted = original(estimator, *args, **kwargs)
            observations.append((fitted.n_iter_, fitted.t_, fitted.coef_.shape, fitted.intercept_.shape))
            return fitted

        original = SGDClassifier.fit
        with patch.object(SGDClassifier, "fit", record):
            train(EXPANDED, initial, x, y)
        self.assertEqual(observations, [(1, 5.0, (1, 20), (1,))] * 3)

    def test_inputs_and_global_rng(self):
        x, y, initial = fixture(MINIMAL, Config())
        before = x.copy(), y.copy(), dumps(initial)
        saved = np.random.get_state()
        self.addCleanup(np.random.set_state, saved)
        np.random.seed(9)
        a = train(MINIMAL, initial, x, y)
        np.random.seed(300)
        self.assertEqual(a, train(MINIMAL, initial, x, y))
        np.testing.assert_array_equal(x, before[0])
        np.testing.assert_array_equal(y, before[1])
        self.assertEqual(before[2], dumps(initial))

    def test_seeds_and_order(self):
        states = []
        for seed in (42, 123, 2026):
            c = Config(epochs=3, seed=seed)
            x, y, state = fixture(MINIMAL, c)
            for k in range(c.epochs):
                expected = np.random.default_rng([seed, 0, 0, k]).permutation(4)
                np.testing.assert_array_equal(epoch_order(c, k, 4), expected)
            states.append(train(MINIMAL, state, x, y).extract()[0].tobytes())
        self.assertEqual(len(set(states)), 3)

    def test_pre_fit_rejections(self):
        x, y, s = fixture(MINIMAL, Config())
        with patch.object(SGDClassifier, "fit", side_effect=AssertionError):
            for bad in (x[0], x[:, :-1], x.astype(float), x + np.nan, x + np.inf, x[:0]):
                with self.assertRaises(ValueError):
                    train(MINIMAL, s, bad, y)
            for bad in (y[:-1], y[:, None], y.astype(bool), y.astype(float), y + 1,
                        np.zeros_like(y), np.ones_like(y)):
                with self.assertRaises(ValueError):
                    train(MINIMAL, s, x, bad)
            with self.assertRaises(ValueError):
                train(EXPANDED, s, x, y)

    def test_public_fit_single_class(self):
        x, y, s = fixture(MINIMAL, Config())
        with self.assertRaisesRegex(ValueError, "class"):
            reference(s, x, np.zeros_like(y), np.arange(len(y)))


class Inference(unittest.TestCase):
    def test_zero_and_tie(self):
        x, _, zero = fixture(MINIMAL, Config(), False)
        p = probabilities(MINIMAL, zero, x)
        self.assertEqual(p.shape, (4, 2))
        self.assertTrue((p == 0.5).all())
        self.assertTrue((classify(MINIMAL, zero, x) == 1).all())
        self.assertFalse(classify(MINIMAL, State.zero(MINIMAL, Config(threshold=0.6)), x).any())

    def test_stability(self):
        x, _, s = fixture(MINIMAL, Config(), False)
        w, b = s.extract()
        w[0, 0] = 1000
        state = State(MINIMAL, s.config, w, b)
        p = probabilities(MINIMAL, state, x)
        self.assertTrue(np.isfinite(p).all() and ((0 <= p) & (p <= 1)).all())
        np.testing.assert_array_equal(p.sum(axis=1), np.ones(4))
        np.testing.assert_array_equal(p[:, 1], [1, 0.5, 0, 1])

    def test_invalid_scores(self):
        x, _, s = fixture(MINIMAL, Config())
        w, b = s.extract()
        w[0, 0] = np.finfo(float).max
        with self.assertRaises(ValueError):
            probabilities(MINIMAL, State(MINIMAL, s.config, w, b), x)
        with self.assertRaises(ValueError):
            probabilities(MINIMAL, s, x + np.nan)


if __name__ == "__main__":
    start = perf_counter()
    report = {name: [measure(spec, nz, n) for nz in (False, True) for n in (1, 3)]
              for name, spec in (("minimal", MINIMAL), ("expanded", EXPANDED))}
    print(json.dumps(dict(synthetic_only=True, rows=4, seed=42, absolute_tolerance=ATOL,
                          runs=report, duration_seconds=perf_counter() - start), indent=2))
