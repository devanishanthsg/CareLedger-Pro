"""Synthetic source tokens and the existing temporary M02 workflow only."""
from collections import Counter
from dataclasses import FrozenInstanceError
import math
import unittest
from unittest.mock import patch

import numpy as np
import test_preprocessing_integration as fixtures

from machine_learning.feature_engineering import diabetes as d
from machine_learning.preprocessing.ingestion import SourceError


class SurveyFeatures(unittest.TestCase):
    def setUp(self):
        self.small = {"BMI": "3.0", "Age": "2.0"}
        self.large = dict(self.small, **{key: "0" for key, _ in d.FLAGS})

    def test_minimal(self):
        self.assertEqual(d.MINIMAL.inputs, ("BMI", "Age"))
        self.assertEqual(d.MINIMAL.dimension, 14)

    def test_expanded(self):
        self.assertEqual(d.EXPANDED.inputs, ("BMI", "Age", "Sex", "Smoker", "PhysActivity",
                                             "Fruits", "Veggies", "HvyAlcoholConsump"))
        self.assertEqual(d.EXPANDED.dimension, 20)

    def test_coordinate_order(self):
        base = ("diabetes.BMI.L",) + tuple(f"diabetes.Age.O.{i}" for i in range(1, 14))
        self.assertEqual(d.MINIMAL.outputs, base)
        self.assertEqual(d.EXPANDED.outputs, base + tuple(
            f"diabetes.{name}.B" for name in d.EXPANDED.inputs[2:]))

    def test_bmi(self):
        self.assertEqual(d.transform(d.MINIMAL, self.small)[0], np.float32(math.log1p(3)))

    def test_all_bands(self):
        for i in range(1, 14):
            out = d.transform(d.MINIMAL, dict(self.small, Age=str(i)))
            np.testing.assert_array_equal(out[1:], np.eye(13)[i - 1])

    def test_bad_age(self):
        for token in ("0", "14", "2.1", "-1", "?", " 3", None, True):
            with self.assertRaises(ValueError):
                d.transform(d.MINIMAL, dict(self.small, Age=token))

    def test_bad_bmi(self):
        for token in ("1.1", "-1", "inf", "NaN", "1e1", "?", "", False, "9" * 101):
            with self.assertRaises(ValueError):
                d.transform(d.MINIMAL, dict(self.small, BMI=token))

    def test_missing(self):
        for field in self.large:
            with self.assertRaises(ValueError):
                d.transform(d.EXPANDED, {k: v for k, v in self.large.items() if k != field})

    def test_binary_coordinates(self):
        for i, key in enumerate(d.EXPANDED.inputs[2:]):
            out = d.transform(d.EXPANDED, dict(self.large, **{key: "1.0"}))
            np.testing.assert_array_equal(out[14:], np.eye(6)[i])
            with self.assertRaises(ValueError):
                d.transform(d.EXPANDED, dict(self.large, **{key: "2"}))

    def test_dtype_and_finiteness(self):
        for spec, row in ((d.MINIMAL, self.small), (d.EXPANDED, self.large)):
            out = d.transform(spec, row)
            self.assertEqual(out.dtype, np.float32)
            self.assertTrue(np.isfinite(out).all())
            self.assertEqual(out.shape, (spec.dimension,))

    def test_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            d.EXPANDED.features[1].categories = ()

    def test_golden_digests(self):
        self.assertEqual(d.digest(d.MINIMAL),
                         "b38a4091ee008c81723a784045f61bad671c4bfbf176f6289cafa0be08a1c899")
        self.assertEqual(d.digest(d.EXPANDED),
                         "153ceca8b0ec2aa7922debfb67a74567d15b63e37fc47a3b11bcfc4255c1c8bb")

    def test_incompatible(self):
        with self.assertRaises(ValueError):
            d.require_compatible(d.MINIMAL, d.EXPANDED)

    def test_contamination(self):
        for key in ("Diabetes_012", "binary_outcome", "patient_nbr", "partition", "Sex"):
            with self.assertRaises(ValueError):
                d.transform(d.MINIMAL, dict(self.small, **{key: "1"}))

    def test_replay_without_mutation(self):
        before = self.large.copy()
        a = d.transform(d.EXPANDED, self.large)
        b = d.transform(d.EXPANDED, dict(reversed(self.large.items())))
        self.assertEqual(a.tobytes(), b.tobytes())
        self.assertEqual(self.large, before)

    def test_clients(self):
        for name, row in (("minimal", self.small), ("expanded", self.large)):
            reference = d.specification(name)
            for age in ("1", "7", "13"):
                client = d.specification(name)
                d.require_compatible(reference, client)
                d.transform(client, dict(row, Age=age))
                np.testing.assert_array_equal(d.transform(client, row), d.transform(reference, row))

    def test_overlap_counts_observations_and_patterns(self):
        stats = d.overlap(dict(training=Counter("aab"), validation=Counter("bcc"),
                               testing=Counter("bbca")))
        self.assertEqual(stats["unique"]["training"], 2)
        self.assertEqual(stats["training_validation"]["later_fraction"], 1 / 3)
        self.assertEqual(stats["training_testing"]["later_hits"], 3)
        self.assertEqual(stats["validation_testing"]["shared"], 2)


class VerifiedSurvey(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.SyntheticWorkflow()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()
        self.session = d.m02.VerifiedPartitions(self.fixture.root)

    def test_alignment_and_exclusion(self):
        for spec in (d.MINIMAL, d.EXPANDED):
            for tag, part in enumerate(d.m02.PARTS, 1):
                expected = [(float(r["BMI"]), int(r["Diabetes_012"] == "2.0"))
                            for t, r in zip(self.fixture.tags[d.TASK], self.fixture.rows[d.TASK],
                                            strict=True) if t == tag]
                actual = list(d.supervised(self.session, spec, part))
                self.assertEqual(len(actual), len(expected))
                for (x, y), (bmi, label) in zip(actual, expected, strict=True):
                    self.assertEqual(y, label)
                    self.assertEqual(x[0], np.float32(math.log1p(bmi)))
                    self.assertEqual(x.size, spec.dimension)

    def test_invalid_partition(self):
        with self.assertRaises(ValueError):
            list(d.supervised(self.session, d.MINIMAL, "all"))

    def test_changed_assignment(self):
        with patch.object(self.session, "_tags", {d.TASK: bytes(15)}):
            with self.assertRaises(ValueError):
                list(d.supervised(self.session, d.MINIMAL, "training"))

    def test_changed_source(self):
        self.fixture.files[d.TASK][0].write_bytes(b"changed synthetic fixture")
        with self.assertRaises((SourceError, ValueError)):
            list(d.supervised(self.session, d.MINIMAL, "testing"))

    def test_aggregate_audit_no_persistence(self):
        def snapshot():
            return {p.name: self.fixture.digest(p) for p in self.fixture.root.iterdir()}

        before = snapshot()
        report = d.verify(self.fixture.root)
        self.assertEqual(report["minimal"]["total"], 14)
        self.assertEqual(report["expanded"]["invalid"], 0)
        self.assertEqual(snapshot(), before)
