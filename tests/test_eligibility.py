"""Synthetic placeholders only. No original records or files are needed."""
from contextlib import redirect_stdout
from io import StringIO
import json
import unittest
from unittest.mock import patch

from machine_learning.preprocessing.eligibility import (
    POLICY, check_mapping, decide, summarize,
)
from machine_learning.preprocessing.ingestion import SourceError
from machine_learning.preprocessing.outcomes import outcome
from machine_learning.preprocessing.schemas import SCHEMAS


def fixture(name, label, code="1"):
    fields = SCHEMAS[name].fields
    data = {SCHEMAS[name].target: label, "patient_nbr": "synthetic-group",
            "encounter_id": "synthetic-key", "discharge_disposition_id": code,
            "A1Cresult": "None"}
    return tuple(data.get(field, "?") for field in fields)


class EligibilityTests(unittest.TestCase):
    def test_survey(self):
        for token, value in (("0.0", 0), ("2.0", 1), ("0", 0), ("2", 1)):
            self.assertEqual(decide("diabetes", token).binary, value)

    def test_prediabetes(self):
        decision = decide("diabetes", "1.0")
        self.assertIsNone(decision.binary)
        self.assertEqual(decision.reason, "prediabetes")

    def test_invalid_survey(self):
        for bad in ("3", "1.1", " 0", "02", "2e0", "NaN", 0, False, None, []):
            with self.assertRaises(SourceError):
                outcome("diabetes", bad)

    def test_repeated_survey(self):
        row = fixture("diabetes", "2.0")
        self.assertEqual(summarize("diabetes", [row, row])["binary"]["1"], 2)
        self.assertEqual(row[0], "2.0")

    def test_cleveland_all_codes(self):
        rows = [fixture("heart", str(i)) for i in range(5)]
        self.assertEqual([outcome("heart", r[-1]) for r in rows], [0, 1, 1, 1, 1])
        self.assertEqual(summarize("heart", rows)["included"], 5)
        self.assertEqual(rows[-1][-3:], ("?", "?", "4"))

    def test_invalid_heart(self):
        for bad in ("0.5", "5", "01", "?", "", "1.0"):
            with self.assertRaises(SourceError):
                outcome("heart", bad)

    def test_readmission(self):
        for label, value in (("<30", 1), (">30", 0), ("NO", 0)):
            self.assertEqual(decide("readmission", label, "3").binary, value)

    def test_invalid_label_even_when_excluded(self):
        for label in ("no", "30", "NO ", "?", "<=30"):
            with self.assertRaises(SourceError):
                decide("readmission", label, "11")

    def test_coverage(self):
        expected = {None: [1, 3, 4, 6, 7, 8, 16, 17, 22, 24],
                    "death": [11, 19, 20, 21], "hospice": [13, 14],
                    "acute_transfer": [2, 29], "unknown": [18, 25, 26],
                    "unresolved": [5, 9, 10, 12, 15, 23, 27, 28, 30]}
        self.assertEqual(set(POLICY), {str(i) for i in range(1, 31)})
        for reason, codes in expected.items():
            for code in codes:
                decision = decide("readmission", "<30", str(code))
                self.assertEqual(decision.reason, reason)
                self.assertEqual(decision.binary, 1 if reason is None else None)

    def test_bad_disposition(self):
        for code in ("?", "31", "02", "2.0", "2 ", "", None, 1):
            with self.assertRaises(SourceError):
                decide("readmission", "NO", code)

    def test_mapping(self):
        valid = {k: k in ("18", "25", "26") for k in POLICY}
        check_mapping(valid)
        for table in ({}, {**valid, "18": False}, {**valid, "31": False}):
            with self.assertRaises(SourceError):
                check_mapping(table)

    def test_repeated_group_and_missing_predictors(self):
        first = fixture("readmission", "<30")
        second = ("synthetic-other",) + first[1:]
        self.assertEqual(summarize("readmission", [first, second])["included"], 2)
        self.assertIn("None", first)
        self.assertIn("?", first)

    def test_reconciliation_and_repeatability(self):
        records = [fixture("readmission", "NO", str(i)) for i in range(1, 31)]
        snapshot = tuple(records)
        report = summarize("readmission", records)
        self.assertEqual(report, summarize("readmission", reversed(records)))
        self.assertEqual(tuple(records), snapshot)
        self.assertEqual(report["source"], 30)
        self.assertEqual(report["included"], 10)
        self.assertEqual(report["excluded"], 20)
        self.assertEqual(sum(report["reasons"].values()), 20)
        self.assertEqual(report["binary"], {"0": 10, "1": 0})

    def test_bad_structure(self):
        for records in ([], [()], [None], ["invalid"]):
            with self.assertRaises(SourceError):
                summarize("heart", records)

    def test_no_record_output_or_files(self):
        output = StringIO()
        with patch("builtins.open", side_effect=AssertionError), \
                patch("io.open", side_effect=AssertionError), redirect_stdout(output):
            result = json.dumps(summarize("readmission", [fixture("readmission", "<30")]))
        self.assertEqual(output.getvalue(), "")
        for private in ("synthetic", "patient_nbr", "encounter_id"):
            self.assertNotIn(private, result)
