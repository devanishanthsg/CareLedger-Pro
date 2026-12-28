from dataclasses import replace
import unittest

import numpy as np

from machine_learning.feature_engineering import diabetes, heart
from machine_learning.models.state import Config, State, identity


class Parameters(unittest.TestCase):
    def test_zero_and_payload(self):
        for spec, size in ((diabetes.MINIMAL, 120), (diabetes.EXPANDED, 168)):
            w, b = State.zero(spec).extract()
            self.assertEqual(w.shape, (1, spec.dimension))
            self.assertEqual(b.shape, (1,))
            self.assertEqual(w.nbytes + b.nbytes, size)
            self.assertFalse(w.any() or b.any())
            self.assertEqual(identity(spec)["classes"], [0, 1])

    def test_no_aliases(self):
        w, b = np.ones((1, 14)), np.array([-0.5])
        state = State(diabetes.MINIMAL, Config(), w, b)
        w.fill(2)
        b.fill(3)
        for array in state.extract():
            array.fill(4)
        first, second = state.extract()
        self.assertTrue((first == 1).all())
        self.assertEqual(second[0], -0.5)

    def test_bad_shape_dtype_or_value(self):
        w, b = State.zero(diabetes.MINIMAL).extract()
        for weights, bias in ((w.T, b), (w.ravel(), b), (w, b.reshape(1, 1)),
                              (w, np.zeros(2)), (w.astype(np.float32), b),
                              (w + np.inf, b), (w, b + np.nan)):
            with self.assertRaises(ValueError):
                State(diabetes.MINIMAL, Config(), weights, bias)

    def test_incompatible_feature_spaces(self):
        for spec in (heart.MINIMAL, replace(diabetes.MINIMAL, version="3"),
                     replace(diabetes.MINIMAL, features=diabetes.MINIMAL.features[::-1])):
            with self.assertRaises(ValueError):
                State.zero(spec)
        with self.assertRaises(ValueError):
            State.zero(diabetes.MINIMAL).check(diabetes.EXPANDED)
