from dataclasses import replace
import unittest

import numpy as np

from machine_learning.feature_engineering.schemas import Feature, Specification
from machine_learning.feature_engineering.transformations import vector
from machine_learning.feature_engineering.compatibility import canonical, digest, require_compatible


def client():
    return Specification("toy", "1", [
        Feature("color", "category", "ink", "one_hot", ["r", "g", "b"], ["red", "green", "blue"]),
        Feature("x", "real", "units", "scale", ["z"], factor=2)], 4)


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.base = client()
        self.color, self.scale = self.base.features

    def incompatible(self, other):
        self.assertNotEqual(digest(self.base), digest(other))
        with self.assertRaises(ValueError):
            require_compatible(self.base, other)

    def test_equivalent_digest(self):
        other = replace(self.base, features=[self.color, replace(self.scale, factor=2.0)])
        self.assertEqual(canonical(self.base), canonical(other))
        require_compatible(self.base, other)

    def test_canonical_fixture(self):
        spec = Specification("toy", "1", [self.scale], 1)
        self.assertIn(b'"factor":"4000000000000000"', canonical(spec))
        self.assertEqual(digest(spec), "4558cad05bb8009c807b4670232ac9f8a489c0efee53b9d95a33583bdb391831")

    def test_category_order(self):
        changed = replace(self.color, categories=self.color.categories[::-1])
        self.incompatible(replace(self.base, features=[changed, self.scale]))

    def test_parameters(self):
        self.incompatible(replace(self.base, features=[self.color, replace(self.scale, factor=3)]))

    def test_task(self):
        self.incompatible(replace(self.base, task="alternative"))

    def test_version(self):
        self.incompatible(replace(self.base, version="2"))

    def test_width(self):
        self.incompatible(replace(self.base, features=[self.scale], dimension=1))

    def test_dtype(self):
        self.incompatible(replace(self.base, dtype="float64"))

    def test_order(self):
        self.incompatible(replace(self.base, features=[self.scale, self.color]))

    def test_three_independent_clients(self):
        probes = []
        for index, local in enumerate(("red", "green", "blue")):
            spec = client()
            require_compatible(self.base, spec)
            value = vector(spec, {"color": local, "x": 0})
            np.testing.assert_array_equal(value[:3], np.eye(3)[index])
            probes.append(vector(spec, {"color": "green", "x": 3}))
        for probe in probes:
            np.testing.assert_array_equal(probe, [0, 1, 0, 6])
