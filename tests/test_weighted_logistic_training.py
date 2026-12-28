import unittest

import numpy as np

from machine_learning.experiments.diabetes_selection import Config, SPECS, State, logistic


class WeightTests(unittest.TestCase):
    def setUp(self):
        self.spec = SPECS[0]
        self.x = np.eye(4, self.spec.dimension, dtype=np.float32)
        self.y = np.array([0, 1, 0, 0])
        self.cfg = Config(epochs=2)
        self.initial = State.zero(self.spec, self.cfg)

    def test_training_mass(self):
        weights = logistic.balanced_weights(self.y)
        np.testing.assert_array_equal(weights, [2/3, 2])
        self.assertAlmostEqual(weights[self.y].sum(), 4)

    def test_invalid(self):
        valid = logistic.balanced_weights(self.y)[self.y]
        for bad in (valid[:-1], valid[:, None], valid[::-1], -valid, valid * np.nan,
                    valid * np.inf, valid.astype(np.float32), valid.tolist()):
            with self.assertRaises(ValueError):
                logistic.train(self.spec, self.initial, self.x, self.y, sample_weight=bad)

    def test_updates_with_permutations(self):
        for samples in (None, logistic.balanced_weights(self.y)[self.y]):
            w = np.zeros(self.spec.dimension)
            b = 0.
            for epoch in range(2):
                for i in logistic.epoch_order(self.cfg, epoch, 4):
                    p = 1 / (1 + np.exp(-w[i] - b))
                    step = .001 * (self.y[i] - p) * (1 if samples is None else samples[i])
                    w *= 1 - .001 * .0001
                    w[i] += step
                    b += step
            state = logistic.train(self.spec, self.initial, self.x, self.y, sample_weight=samples)
            coef, bias = state.extract()
            np.testing.assert_allclose(coef.ravel(), w, atol=2e-15, rtol=0)
            np.testing.assert_allclose(bias, [b], atol=2e-15, rtol=0)
