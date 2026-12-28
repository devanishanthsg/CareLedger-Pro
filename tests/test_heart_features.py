"""Synthetic tokens and temporary M02 integration fixtures only."""
from dataclasses import replace
import math
import unittest
from unittest.mock import patch

import numpy as np
import test_preprocessing_integration as fixtures

from machine_learning.feature_engineering import heart as h
from machine_learning.preprocessing.ingestion import SourceError
from machine_learning.preprocessing.transformation_state import BoundaryError, Operation


class ClevelandFeatures(unittest.TestCase):
    def setUp(self):
        self.base = dict(age="3.0", cp="1", trestbps="4")
        self.full = dict(self.base, sex="0", chol="5", fbs="1", restecg="2",
                         thalach="6", exang="0", oldpeak="-0.5", slope="3")

    def test_minimal(self):
        self.assertEqual(h.MINIMAL.inputs, tuple(self.base))
        self.assertEqual(h.MINIMAL.dimension, 6)

    def test_expanded(self):
        self.assertEqual(h.EXPANDED.inputs, tuple(self.full))
        self.assertEqual(h.EXPANDED.dimension, 18)

    def test_order(self):
        names = ("age.L cp.O.1 cp.O.2 cp.O.3 cp.O.4 trestbps.L sex.B chol.L fbs.B "
                 "restecg.O.0 restecg.O.1 restecg.O.2 thalach.L exang.B oldpeak.I "
                 "slope.O.1 slope.O.2 slope.O.3").split()
        expected = tuple("heart." + item for item in names)
        self.assertEqual(h.EXPANDED.outputs, expected)
        self.assertEqual(h.MINIMAL.outputs, expected[:6])

    def test_chest_pain(self):
        for i in range(4):
            x = h.transform(h.MINIMAL, dict(self.base, cp=f"{i + 1}.0"))
            np.testing.assert_array_equal(x[1:5], np.eye(4)[i])

    def test_numeric_and_signed_decimal(self):
        x = h.transform(h.EXPANDED, self.full)
        expected = np.array([math.log1p(v) for v in (3, 4, 5, 6)], dtype=np.float32)
        np.testing.assert_array_equal(x[[0, 5, 7, 12]], expected)
        self.assertEqual(x[14], -0.5)

    def test_ecg_and_slope(self):
        for i in range(3):
            x = h.transform(h.EXPANDED, dict(self.full, restecg=str(i), slope=str(i + 1)))
            np.testing.assert_array_equal(x[9:12], np.eye(3)[i])
            np.testing.assert_array_equal(x[15:], np.eye(3)[i])

    def test_binary(self):
        for bit in ("0", "1"):
            x = h.transform(h.EXPANDED, dict(self.full, sex=bit, exang=bit, fbs=bit))
            np.testing.assert_array_equal(x[[6, 8, 13]], [int(bit)] * 3)

    def test_invalid_categories(self):
        for key, token in (("cp", "0"), ("cp", "5"), ("slope", "0"), ("restecg", "3"),
                           ("exang", "2"), ("sex", "-1"), ("fbs", "1.5")):
            with self.assertRaises(ValueError):
                h.transform(h.EXPANDED, dict(self.full, **{key: token}))

    def test_bad_numbers(self):
        for key in ("age", "trestbps", "chol", "thalach", "oldpeak"):
            for value in ("NaN", "inf", True, " 1", "1e2", "9" * 400):
                with self.assertRaises(ValueError):
                    h.transform(h.EXPANDED, dict(self.full, **{key: value}))
        for value in ("-1", "3.5"):
            with self.assertRaises(ValueError):
                h.transform(h.MINIMAL, dict(self.base, age=value))

    def test_missing(self):
        for key in self.full:
            for value in ("?", "", None):
                with self.assertRaises(ValueError):
                    h.transform(h.EXPANDED, dict(self.full, **{key: value}))
            with self.assertRaises(ValueError):
                h.transform(h.EXPANDED, {k: v for k, v in self.full.items() if k != key})

    def test_forbidden(self):
        for key in ("num", "thal", "ca", "ca_missing", "group_id", "binary_outcome", "id"):
            with self.assertRaises(ValueError):
                h.transform(h.EXPANDED, dict(self.full, **{key: "0"}))

    def test_dtype_and_immutability(self):
        original = self.full.copy()
        x = h.transform(h.EXPANDED, self.full)
        self.assertTrue(np.isfinite(x).all())
        self.assertEqual(x.dtype, np.float32)
        self.assertEqual(x.shape, (18,))
        self.assertEqual(self.full, original)
        with self.assertRaises(ValueError):
            h.transform(replace(h.EXPANDED, version="3"), self.full)

    def test_digests(self):
        self.assertEqual(h.digest(h.MINIMAL),
                         "f5204aefc0c6c75943e2c5d9798df4fcb20e31b64a0f0db7196c8c34be4a834b")
        self.assertEqual(h.digest(h.EXPANDED),
                         "9da9c93c594ea14da65bfb34d83d4578ffe40a72afc655fe6b20653db6eec9d7")
        with self.assertRaises(ValueError):
            h.require_compatible(h.MINIMAL, h.EXPANDED)

    def test_three_clients(self):
        for name, row in (("minimal", self.base), ("expanded", self.full)):
            reference = h.specification(name)
            for code in ("2", "3", "4"):
                client = h.specification(name)
                h.require_compatible(reference, client)
                h.transform(client, dict(row, cp=code))
                np.testing.assert_array_equal(h.transform(client, row), h.transform(reference, row))


class PublicAccess(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.SyntheticWorkflow()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()
        self.session = h.m02.VerifiedPartitions(self.fixture.root)
        self.binding = self.session.binding("heart")

    def test_source_order_alignment(self):
        for number, part in enumerate(h.m02.PARTS, 1):
            expected = [((r["cp"], r["age"]), int(r["num"] != "0"))
                        for tag, r in zip(self.fixture.tags["heart"], self.fixture.rows["heart"],
                                          strict=True) if tag == number]
            actual = list(self.session.supervised(self.binding, part, ("cp", "age")))
            self.assertEqual(actual, expected)
            for spec in (h.MINIMAL, h.EXPANDED):
                for (x, y), ((_, age), label) in zip(h.supervised(self.session, spec, part),
                                                     expected, strict=True):
                    self.assertEqual(y, label)
                    self.assertEqual(x[0], np.float32(math.log1p(int(age))))

    def test_exclusions(self):
        for study, key in (("diabetes", "BMI"), ("readmission", "age")):
            binding = self.session.binding(study)
            rows = [pair for p in h.m02.PARTS
                    for pair in self.session.supervised(binding, p, (key,))]
            self.assertEqual(len(rows), 14)
            self.assertEqual(sum(label for _, label in rows), 7)

    def test_invalid_binding_and_partition(self):
        for binding in (replace(self.binding, study="invalid"), replace(self.binding), None):
            with self.assertRaises(BoundaryError):
                list(self.session.supervised(binding, "training", ("age",)))
        for part in ("all", "test", None):
            with self.assertRaises(BoundaryError):
                list(self.session.supervised(self.binding, part, ("age",)))

    def test_restricted_inputs(self):
        for study, keys in (("heart", ("num", "partition", "group_id", "binary_outcome")),
                            ("diabetes", ("Diabetes_012",)),
                            ("readmission", ("patient_nbr", "encounter_id", "readmitted",
                                             "discharge_disposition_id"))):
            for key in keys:
                with self.assertRaises(BoundaryError):
                    list(self.session.supervised(self.session.binding(study), "training", (key,)))
        for inputs in ((), ("cp", "cp"), ["cp"]):
            with self.assertRaises(BoundaryError):
                list(self.session.supervised(self.binding, "training", inputs))

    def test_membership_tampering(self):
        with patch.object(self.session, "_tags", {"heart": bytes(14)}):
            with self.assertRaises(BoundaryError):
                list(h.supervised(self.session, h.MINIMAL, "training"))

    def test_source_tampering(self):
        self.fixture.files["heart"][0].write_bytes(b"altered synthetic source")
        with self.assertRaises(SourceError):
            list(h.supervised(self.session, h.MINIMAL, "testing"))

    def test_fit_remains_training_only(self):
        op = Operation(self.binding, "count", "1", {}, lambda rows, config: sum(1 for _ in rows),
                       lambda row, params, config: params)
        for part in ("validation", "testing"):
            with self.assertRaises(BoundaryError):
                self.session.fit(op, partition=part)

    def test_diabetes_uses_public_method(self):
        with patch.object(self.session, "supervised", wraps=self.session.supervised) as call:
            rows = list(h.diabetes.supervised(self.session, h.diabetes.MINIMAL, "training"))
            call.assert_called_once_with(self.session.binding("diabetes"), "training", ("BMI", "Age"))
            self.assertEqual(len(rows), 10)

    def test_overlap_and_no_persistence(self):
        def snapshot():
            return {p.name: self.fixture.digest(p) for p in self.fixture.root.iterdir()}

        before = snapshot()
        result = h.verify_heart(self.session)
        for name in ("minimal", "expanded"):
            self.assertEqual(result[name]["total"], 14)
            stats = result[name]["overlap"]
            self.assertEqual(stats["unique"], dict(training=5, validation=1, testing=1))
            self.assertEqual(stats["training_testing"]["shared"], 0)
        self.assertEqual(snapshot(), before)
