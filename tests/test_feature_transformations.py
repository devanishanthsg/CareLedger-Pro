import unittest
from unittest.mock import patch

import numpy as np
import test_preprocessing_integration as fixtures

from machine_learning.feature_engineering.schemas import Feature, Specification
from machine_learning.feature_engineering.transformations import vector, verified_vectors
from machine_learning.preprocessing.boundaries import VerifiedPartitions
from machine_learning.preprocessing.transformation_state import BoundaryError


def single(feature):
    return Specification("toy", "1", [feature], len(feature.outputs))


def numeric(op, **params):
    return single(Feature("x", "real", "units", op, ["v"], **params))


class VectorTests(unittest.TestCase):
    def setUp(self):
        self.cat = Feature("mode", "category", "switch", "one_hot",
                           ["off", "idle", "on"], ["No", "None", "Yes"])

    def test_binary(self):
        spec = single(Feature("mode", "category", "switch", "binary", ["v"], ["Yes", "No"]))
        for i, key in enumerate(("Yes", "No")):
            np.testing.assert_array_equal(vector(spec, {"mode": key}), [i])

    def test_absent_local_categories(self):
        np.testing.assert_array_equal(vector(single(self.cat), {"mode": "None"}), [0, 1, 0])

    def test_unknown_rejected(self):
        with self.assertRaises(ValueError):
            vector(single(self.cat), {"mode": "other"})

    def test_status_channels(self):
        spec = single(Feature("x", "category", "switch", "one_hot",
                              ["negative", "skipped", "missing", "unknown"], ["No", "None"],
                              missing_token="?", unknown_slot=True, allow_absent=True))
        for index, value in enumerate(("No", "None", "?", "other")):
            np.testing.assert_array_equal(vector(spec, {"x": value}), np.eye(4)[index])
        np.testing.assert_array_equal(vector(spec, {}), np.eye(4)[2])
        for value in (None, True, 1, "", " No", "a\nb"):
            with self.assertRaises(ValueError):
                vector(spec, {"x": value})

    def test_identity(self):
        self.assertEqual(vector(numeric("identity"), {"x": "-2.5"})[0], -2.5)

    def test_scale(self):
        self.assertEqual(vector(numeric("scale", factor=2), {"x": 3})[0], 6)

    def test_affine(self):
        self.assertEqual(vector(numeric("affine", factor=2, offset=-1), {"x": 3})[0], 5)

    def test_log(self):
        self.assertAlmostEqual(float(vector(numeric("log1p"), {"x": 1})[0]), np.log(2))

    def test_negative_log(self):
        with self.assertRaises(ValueError):
            vector(numeric("log1p"), {"x": -0.1})

    def test_input_validation(self):
        for value in (True, None, " 1", "1_2", "1e", "", "NaN", "inf", np.inf, np.nan, "1e-999"):
            with self.assertRaises(ValueError):
                vector(numeric("identity"), {"x": value})

    def test_integer_domain(self):
        spec = single(Feature("x", "integer", "units", "identity", ["v"]))
        for value in ("2.5", "2.0000000000000001", 1.5):
            with self.assertRaises(ValueError):
                vector(spec, {"x": value})

    def test_overflow(self):
        for factor in (1, 1e300):
            with self.assertRaises(ValueError):
                vector(numeric("scale", factor=factor), {"x": 1e100})

    def test_missing_indicator(self):
        spec = single(Feature("x", "integer", "units", "identity", ["v", "missing"],
                              missing_token="?", replacement=0))
        np.testing.assert_array_equal(vector(spec, {"x": "?"}), [0, 1])
        np.testing.assert_array_equal(vector(spec, {"x": 0}), [0, 0])
        with self.assertRaises(ValueError):
            vector(spec, {})

    def test_order_dtype_and_no_mutation(self):
        spec = Specification("toy", "1", [self.cat, numeric("identity").features[0]], 4)
        record = {"x": 2, "mode": "Yes"}
        with patch("builtins.open", side_effect=AssertionError):
            a = vector(spec, record)
            b = vector(spec, record)
        self.assertEqual(record, {"x": 2, "mode": "Yes"})
        self.assertEqual(a.dtype, np.float32)
        self.assertEqual(a.shape, (4,))
        np.testing.assert_array_equal(a, [0, 0, 1, 2])
        np.testing.assert_array_equal(a, b)

    def test_strict_fields(self):
        for record in ({}, {"x": 1, "label": 1}, {"x": 1, "extra": 2}):
            with self.assertRaises(ValueError):
                vector(numeric("identity"), record)

    def test_verified_projection_without_fit(self):
        fixture = fixtures.SyntheticWorkflow()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        session = VerifiedPartitions(fixture.root)
        spec = Specification("heart", "1", [
            Feature("age", "integer", "synthetic units", "identity", ["v"])], 1)
        with patch.object(session, "fit", side_effect=AssertionError):
            for part, count in zip(("training", "validation", "testing"), session.binding("heart").counts):
                rows = list(verified_vectors(session, spec, part))
                self.assertEqual(len(rows), count)
                self.assertTrue(all(row.shape == (1,) for row in rows))
            with self.assertRaises(BoundaryError):
                list(verified_vectors(session, spec, "all"))
