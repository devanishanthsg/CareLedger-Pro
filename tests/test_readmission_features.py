"""Synthetic readmission regression checks. No external data access."""
from dataclasses import FrozenInstanceError
import math
import unittest

import numpy as np
import test_preprocessing_integration as fixtures

from machine_learning.feature_engineering import readmission as r
from machine_learning.preprocessing.eligibility import decide


class Features(unittest.TestCase):
    def setUp(self):
        self.base = dict(age="[0-10)", number_outpatient="0", number_emergency="1",
                         number_inpatient="2")
        self.full = dict(self.base, time_in_hospital="3", num_lab_procedures="4",
                         num_procedures="5", num_medications="6", max_glu_serum="None",
                         A1Cresult="Norm")

    def test_minimal(self):
        self.assertEqual(r.MINIMAL.inputs, tuple(self.base))
        self.assertEqual(r.MINIMAL.dimension, 13)

    def test_expanded(self):
        self.assertEqual(r.EXPANDED.inputs, tuple(self.full))
        self.assertEqual(r.EXPANDED.dimension, 25)

    def test_output_order(self):
        names = [f"age.O.[{i}-{i+10})" for i in range(0, 100, 10)]
        names.extend(key + ".L" for key in tuple(self.full)[1:8])
        names.extend("max_glu_serum.O." + code for code in ("None", "Norm", ">200", ">300"))
        names.extend("A1Cresult.O." + code for code in ("None", "Norm", ">7", ">8"))
        expected = tuple("readmission." + key for key in names)
        self.assertEqual(r.MINIMAL.outputs, expected[:13])
        self.assertEqual(r.EXPANDED.outputs, expected)

    def test_every_age_band(self):
        for i in range(10):
            row = dict(self.base, age=f"[{10*i}-{10*i+10})")
            np.testing.assert_array_equal(r.transform(r.MINIMAL, row)[:10], np.eye(10)[i])

    def test_counts_and_zero(self):
        out = r.transform(r.EXPANDED, self.full)
        expected = np.array([math.log1p(i) for i in range(7)], dtype=np.float32)
        np.testing.assert_array_equal(out[10:17], expected)
        self.assertEqual(out[10], 0)

    def test_bad_counts(self):
        for key in tuple(self.full)[1:8]:
            for value in ("-1", "1.5", "1.0", "1e2", "NaN", "inf", True, " 2", "9" * 400):
                with self.assertRaises(ValueError):
                    r.transform(r.EXPANDED, dict(self.full, **{key: value}))

    def test_source_stay_limits(self):
        for value in ("0", "15"):
            with self.assertRaises(ValueError):
                r.transform(r.EXPANDED, dict(self.full, time_in_hospital=value))
        for value in ("1", "14"):
            r.transform(r.EXPANDED, dict(self.full, time_in_hospital=value))

    def test_lab_states(self):
        for key, codes, offset in (("max_glu_serum", ("None", "Norm", ">200", ">300"), 17),
                                   ("A1Cresult", ("None", "Norm", ">7", ">8"), 21)):
            for index, token in enumerate(codes):
                out = r.transform(r.EXPANDED, dict(self.full, **{key: token}))
                np.testing.assert_array_equal(out[offset:offset+4], np.eye(4)[index])

    def test_unknown_categories(self):
        for key in ("age", "max_glu_serum", "A1Cresult"):
            for token in ("Unknown", "N/A", "none", "[0,10)", "No", "0"):
                with self.assertRaises(ValueError):
                    r.transform(r.EXPANDED, dict(self.full, **{key: token}))

    def test_missing(self):
        for key in self.full:
            with self.assertRaises(ValueError):
                r.transform(r.EXPANDED, {k: v for k, v in self.full.items() if k != key})
            for value in (None, "?", ""):
                with self.assertRaises(ValueError):
                    r.transform(r.EXPANDED, dict(self.full, **{key: value}))

    def test_restricted_and_withheld(self):
        for key in ("patient_nbr", "encounter_id", "readmitted", "binary_outcome", "group_id",
                    "partition", "discharge_disposition_id", "diag_1", "number_diagnoses",
                    "race", "payer_code", "weight", "insulin", "gender", "medical_specialty"):
            with self.assertRaises(ValueError):
                r.transform(r.EXPANDED, dict(self.full, **{key: "1"}))

    def test_dtype_and_determinism(self):
        before = self.full.copy()
        out = r.transform(r.EXPANDED, self.full)
        self.assertEqual(out.dtype, np.float32)
        self.assertEqual(out.shape, (25,))
        self.assertTrue(np.isfinite(out).all())
        self.assertEqual(out.tobytes(), r.transform(r.EXPANDED, before).tobytes())
        self.assertEqual(self.full, before)

    def test_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            r.MINIMAL.features[0].categories = ()

    def test_digests(self):
        self.assertEqual(r.digest(r.MINIMAL),
                         "9bd1bffd02b3a75f2a32b4abe1b1a3a0c292ddc0b88d71cf72f7bfe4901116d5")
        self.assertEqual(r.digest(r.EXPANDED),
                         "e04c68f163682a9f885e9a59aed2c1db0c2fc4a34ebdd1e8712cd7663551d1de")

    def test_incompatibility(self):
        with self.assertRaises(ValueError):
            r.require_compatible(r.MINIMAL, r.EXPANDED)

    def test_three_clients(self):
        for name, row in (("minimal", self.base), ("expanded", self.full)):
            ref = r.specification(name)
            for age in ("[0-10)", "[30-40)", "[90-100)"):
                client = r.specification(name)
                r.require_compatible(ref, client)
                r.transform(client, dict(row, age=age))
                np.testing.assert_array_equal(r.transform(client, row), r.transform(ref, row))

    def test_label_policy(self):
        for code, label in (("<30", 1), (">30", 0), ("NO", 0)):
            self.assertEqual(decide(r.TASK, code, "1").binary, label)
            self.assertIsNone(decide(r.TASK, code, "11").binary)


class VerifiedEncounters(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.SyntheticWorkflow()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()

    def test_same_row_and_repeated_encounters(self):
        rows = self.fixture.rows[r.TASK]
        for index, row in enumerate(rows):
            row["number_outpatient"] = str(index)
        self.fixture.write_source(r.TASK)
        self.fixture.freeze()
        session = r.m02.VerifiedPartitions(self.fixture.root)
        seen = set()
        for tag, part in enumerate(r.m02.PARTS, 1):
            expected = [row for t, row in zip(self.fixture.tags[r.TASK], rows, strict=True)
                        if t == tag]
            patients = {row["patient_nbr"] for row in expected}
            self.assertFalse(seen & patients)
            self.assertEqual(len(expected), len(patients) * 2)
            seen.update(patients)
            for spec in (r.MINIMAL, r.EXPANDED):
                pairs = r.supervised(session, spec, part)
                for (x, y), row in zip(pairs, expected, strict=True):
                    self.assertEqual(x[10], np.float32(math.log1p(int(row["number_outpatient"]))))
                    self.assertEqual(y, int(row["readmitted"] == "<30"))
        self.assertEqual(len(seen), 7)

    def test_overlap_without_persistence(self):
        def snapshot():
            return {p.name: self.fixture.digest(p) for p in self.fixture.root.iterdir()}

        before = snapshot()
        report = r.verify(self.fixture.root)
        self.assertFalse(any(report["patient_overlaps"].values()))
        for name in ("minimal", "expanded"):
            self.assertEqual(report[name]["total"], 14)
            overlap = report[name]["overlap"]
            self.assertEqual(overlap["training_testing"]["shared"], 1)
            self.assertEqual(overlap["training_validation"]["later_fraction"], 1.0)
        self.assertEqual(snapshot(), before)
