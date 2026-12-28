from dataclasses import FrozenInstanceError, replace
import unittest

from machine_learning.feature_engineering.schemas import Feature, Specification


class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.f = Feature("shade", "category", "paint", "one_hot", ["a", "b"], ["red", "blue"])
        self.s = Specification("paint", "1.2", [self.f], 2)

    def test_declared_order(self):
        self.assertEqual(self.s.inputs, ("shade",))
        self.assertEqual(self.s.outputs, ("a", "b"))

    def test_duplicate_sources(self):
        other = replace(self.f, outputs=("x", "y"))
        with self.assertRaises(ValueError):
            replace(self.s, features=[self.f, other], dimension=4)

    def test_duplicate_coordinates(self):
        with self.assertRaises(ValueError):
            replace(self.s, features=[self.f, replace(self.f, name="ink")], dimension=4)

    def test_invalid_dimensions(self):
        for width in (True, 2.0, 0, 3):
            with self.assertRaises(ValueError):
                replace(self.s, dimension=width)

    def test_invalid_identity(self):
        for params in (dict(version=""), dict(version="01"), dict(task=" "), dict(dtype="int8")):
            with self.assertRaises(ValueError):
                replace(self.s, **params)

    def test_invalid_operations(self):
        for params in (dict(op="learn"), dict(op_version="2"), dict(op="binary"),
                       dict(factor=2), dict(allow_absent=1)):
            with self.assertRaises(ValueError):
                replace(self.f, **params)

    def test_ambiguous_categories(self):
        for cats in (["a", "a"], {"a", "b"}, ["a", 1], [" a", "b"], ["a", ""]):
            with self.assertRaises(ValueError):
                replace(self.f, categories=cats)
        with self.assertRaises(ValueError):
            replace(self.f, missing_token="red", outputs=("x", "y", "z"))

    def test_nested_immutability(self):
        cats = ["red", "blue"]
        fields = [replace(self.f, categories=cats)]
        spec = replace(self.s, features=fields)
        fields.clear()
        cats.reverse()
        self.assertEqual(spec, self.s)
        with self.assertRaises(FrozenInstanceError):
            spec.features[0].op = "identity"
        with self.assertRaises(TypeError):
            spec.features[0].categories[0] = "green"

    def test_bad_parameters(self):
        for params in (dict(factor=True), dict(factor=float("inf")), dict(factor=0),
                       dict(factor=1, offset=1), dict(factor=1, replacement=0), {}):
            with self.assertRaises(ValueError):
                Feature("x", "real", "units", "scale", ("x",), **params)

    def test_restricted_names(self):
        for name in ("Diabetes_012", "num", "readmitted", "patient_nbr", "encounter_id",
                     "discharge_disposition_id", "group_id", "partition", "binary_outcome"):
            with self.assertRaises(ValueError):
                replace(self.f, name=name)
        with self.assertRaises(ValueError):
            replace(self.s, task="heart")
