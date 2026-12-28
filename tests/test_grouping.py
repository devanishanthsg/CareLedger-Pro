"""Nonclinical synthetic grouping tests."""
import unittest

from machine_learning.preprocessing.grouping import collect, pattern
from machine_learning.preprocessing.ingestion import SourceError
from machine_learning.preprocessing.schemas import SCHEMAS


def encounter(event, patient, label, disposition="1"):
    fields = SCHEMAS["readmission"].fields
    tokens = dict(encounter_id=event, patient_nbr=patient, readmitted=label,
                  discharge_disposition_id=disposition)
    return tuple(tokens.get(k, "?") for k in fields)


class GroupTests(unittest.TestCase):
    def test_canonical_numeric(self):
        self.assertEqual(pattern(["1.0", "02"]), pattern(["1", "2.00"]))
        self.assertNotEqual(pattern(["1", "23"]), pattern(["12", "3"]))

    def test_missing_marker(self):
        self.assertEqual(pattern(["?", "0"]), pattern(["?", "0.0"]))
        self.assertNotEqual(pattern(["?", "0"]), pattern(["0", "?"]))

    def test_survey_outcome_excluded_from_key(self):
        rows = [(t,) + ("1.0",)*21 for t in ("0.0", "1.0", "2.0", "2.0")]
        snapshot = list(rows)
        pop = collect("diabetes", rows)
        self.assertEqual(pop.groups.tolist(), [0, 0, 0])
        self.assertEqual(pop.positions.tolist(), [0, 2, 3])
        self.assertEqual(pop.labels.tolist(), [0, 1, 1])
        self.assertEqual(snapshot, rows)

    def test_all_predictors_used(self):
        for name, width in (("diabetes", 21), ("heart", 13)):
            values = [["0"]*width for _ in range(width+1)]
            for i in range(width):
                values[i][i] = "1"
            rows = [tuple(["0.0"]+v if name == "diabetes" else v+["0"]) for v in values]
            self.assertEqual(len(set(collect(name, rows).groups)), width+1)

    def test_heart_conflict(self):
        pop = collect("heart", [("0",)*11 + ("?", "?", t) for t in ("0", "4")])
        self.assertEqual(pop.groups.tolist(), [0, 0])
        self.assertEqual(pop.labels.tolist(), [0, 1])

    def test_repeated_patient(self):
        rows = [encounter("1", "8", "<30"), encounter("2", "8", "NO"),
                encounter("3", "9", "NO"), encounter("4", "8", "NO", "11")]
        pop = collect("readmission", rows)
        self.assertEqual(pop.groups.tolist(), [0, 0, 1])
        self.assertEqual(pop.labels.tolist(), [1, 0, 0])
        self.assertEqual(pop.positions.tolist(), [0, 1, 2])

    def test_bad_identifiers(self):
        for invalid in (None, "", "?", "abc", "1.2", " 1", "-1"):
            for event, person in (("1", invalid), (invalid, "2")):
                with self.assertRaises(SourceError):
                    collect("readmission", [encounter(event, person, "NO")])

    def test_duplicate_encounter_even_if_excluded(self):
        with self.assertRaises(SourceError):
            collect("readmission", [encounter("1", "2", "NO"),
                                    encounter("1", "3", "NO", "11")])
