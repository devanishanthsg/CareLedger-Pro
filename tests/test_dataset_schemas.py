"""Synthetic representation and role tests, with no encounter data."""
from pathlib import Path
import tempfile
import unittest

from machine_learning.preprocessing.schemas import SCHEMAS, Schema
from machine_learning.preprocessing.validation import classify, validated_rows


def rule(study, field):
    schema = SCHEMAS[study]
    return schema.rules[schema.fields.index(field)]


class SchemaTests(unittest.TestCase):
    def test_roles(self):
        for schema, size in zip(SCHEMAS.values(), (21, 13, 47), strict=True):
            self.assertEqual(len(schema.candidates), size)
            self.assertNotIn(schema.target, schema.candidates)
            self.assertTrue(set(schema.identifiers).isdisjoint(schema.candidates))
        self.assertEqual(SCHEMAS["readmission"].identifiers, ("encounter_id", "patient_nbr"))

    def test_numeric_categories(self):
        field = rule("diabetes", "HighBP")
        for text in ("1", "1.0", "0.00"):
            self.assertEqual(classify(field, text), "valid")
        for text in ("1.5", "2", "NaN", "?", "Inf", "1e1", ""):
            self.assertEqual(classify(field, text), "unexpected")

    def test_ordinal(self):
        self.assertEqual(classify(rule("diabetes", "Education"), "7"), "unexpected")

    def test_targets(self):
        for schema in SCHEMAS.values():
            field = rule(schema.name, schema.target)
            for text in ("?", "invalid", "9"):
                self.assertEqual(classify(field, text), "unexpected")

    def test_heart(self):
        self.assertEqual(classify(rule("heart", "oldpeak"), "1.5"), "valid")
        self.assertEqual(classify(rule("heart", "thal"), "4"), "unexpected")
        self.assertEqual(classify(rule("heart", "ca"), "?"), "missing")
        self.assertEqual(classify(rule("heart", "cp"), "?"), "unexpected")

    def test_identifiers(self):
        for field in SCHEMAS["readmission"].identifiers:
            for text in ("", "?", "a", "0.1"):
                self.assertEqual(classify(rule("readmission", field), text), "unexpected")

    def test_lookup(self):
        field = rule("readmission", "admission_type_id")
        for code, status in (("1", "valid"), ("2", "unknown"), ("3", "unexpected")):
            self.assertEqual(classify(field, code, {"1": False, "2": True}), status)

    def test_preserved_tokens(self):
        names = ("diag_1", "diag_2", "max_glu_serum", "A1Cresult", "readmitted")
        fixture = Schema("readmission", names, tuple(rule("readmission", k) for k in names),
                         "readmitted")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tokens.csv"
            path.write_text(",".join(names) + "\n001.20,?,None,None,NO")
            self.assertEqual(list(validated_rows(path, fixture)),
                             [("001.20", "?", "None", "None", "NO")])

    def test_types(self):
        for name, text in (("diag_1", "invalid"), ("num_lab_procedures", "1.5"),
                           ("A1Cresult", "null"), ("gender", "")):
            self.assertEqual(classify(rule("readmission", name), text), "unexpected")
