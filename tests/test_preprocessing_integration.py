"""End-to-end tests with generated tokens, local fixture manifests and real M02 logic."""
import csv
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from machine_learning.preprocessing import boundaries as b, eligibility as e
from machine_learning.preprocessing import ingestion, partitioning as p, validation
from machine_learning.preprocessing.schemas import SCHEMAS
from machine_learning.preprocessing.transformation_state import BoundaryError, Operation


class SyntheticWorkflow(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.files = {}
        self.rows = {}
        self.freeze_path = self.root / "partition-manifest.json"
        # Redirect only fixture paths and trusted fingerprints. No stubbed algorithms.
        for module in (b, p, e, validation):
            self.enterContext(patch.object(module, "sources", return_value=self.files))
        self.enterContext(patch.object(e, "DOCS", self.root))
        self.enterContext(patch.object(p, "FROZEN", self.freeze_path))
        self.pins = {}
        self.enterContext(patch.object(b, "PINNED", self.pins))

        mapping = self.root / "lookup.csv"
        with mapping.open("w", newline="") as stream:
            writer = csv.writer(stream)
            for field in ("admission_type_id", e.DISPOSITION, "admission_source_id"):
                writer.writerow([field, "description"])
                for code in range(1, 31):
                    writer.writerow([code, "NULL" if code in (18, 25, 26) else "fixture"])
        self.files["mapping"] = (mapping, self.digest(mapping))
        self.enterContext(patch.object(e, "LOOKUP_SHA", self.files["mapping"][1]))

        labels = {"diabetes": ("0.0", "2.0"), "heart": ("0", "4"),
                  "readmission": ("NO", "<30")}
        audit = {}
        for name, schema in SCHEMAS.items():
            records = []
            for i in range(14):
                row = {key: str(rule.domain[0]) if rule.domain else "1"
                       for key, rule in zip(schema.fields, schema.rules)}
                row[schema.target] = labels[name][i % 2]
                if name == "diabetes":
                    row["BMI"] = str(i // 2 + 1)
                elif name == "heart":
                    row.update(age=str(i // 2 + 1), ca="?", thal="?")
                else:
                    row.update(encounter_id=str(800+i), patient_nbr=str(900+i//2),
                               weight="?", diag_1="001", time_in_hospital="2")
                records.append(row)
            counts = dict.fromkeys(e.LABELS[name], 0)
            counts.update(dict.fromkeys(labels[name], 7))
            if name == "diabetes":
                records.append(dict(records[0], Diabetes_012="1.0"))
                counts["1.0"] = 1
            elif name == "readmission":
                records.append(dict(records[0], encounter_id="899",
                                    discharge_disposition_id="11", time_in_hospital="88888"))
                counts["NO"] += 1
            self.rows[name] = records
            audit[name] = dict(records=len(records), targets=counts)
            self.write_source(name)
        (self.root / "dataset-audit-summary.json").write_text(json.dumps(audit))
        self.freeze()

    @staticmethod
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def write_source(self, name):
        path = self.root / (name + ".csv")
        schema = SCHEMAS[name]
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, schema.fields)
            if schema.header:
                writer.writeheader()
            writer.writerows(self.rows[name])
        self.files[name] = path, self.digest(path)

    def freeze(self):
        self.evidence = e.run(self.root)
        (self.root / "eligibility-summary.json").write_text(json.dumps(self.evidence))
        manifest, self.tags, _ = p.generate(self.root)
        self.freeze_path.write_text(json.dumps(manifest))
        self.pins.update({name: stats["assignment_sha256"]
                          for name, stats in manifest["studies"].items()})

    def test_source_to_verified_views_and_replay(self):
        before = {f.name: self.digest(f) for f in self.root.iterdir()}
        session = b.VerifiedPartitions(self.root)
        self.assertEqual(p.replay(self.root)[0], self.tags)
        for study, width in (("diabetes", 21), ("heart", 13), ("readmission", 46)):
            binding = session.binding(study)
            cohort = self.evidence["cohorts"][study]
            self.assertEqual(cohort["binary"], {"0": 7, "1": 7})
            self.assertEqual(cohort["excluded"], int(study != "heart"))
            self.assertEqual(binding.counts, (10, 2, 2))
            self.assertEqual(self.tags[study].count(0), cohort["excluded"])
            for i in range(0, 14, 2):
                self.assertEqual(self.tags[study][i], self.tags[study][i+1])
            for part, count in zip(b.PARTS, binding.counts):
                view = list(session.predictors(binding, part))
                self.assertEqual(len(view), count)
                self.assertTrue(all(len(row) == width for row in view))
                self.assertEqual(view[::2], view[1::2])
                if study == "heart":
                    self.assertTrue(all(row[-2:] == ("?", "?") for row in view))
                if study == "readmission":
                    fields = [f[0] for f in binding.features]
                    for row in view:
                        self.assertEqual(row[fields.index("diag_1")], "001")
                        self.assertEqual(row[fields.index("weight")], "?")
                        self.assertEqual(row[fields.index("A1Cresult")], "None")
                        self.assertNotIn("88888", row)
        self.assertEqual(before, {f.name: self.digest(f) for f in self.root.iterdir()})

    def test_frozen_lifecycle_with_counterfactual_held_out_values(self):
        session = b.VerifiedPartitions(self.root)
        binding = session.binding("readmission")
        fields = [f[0] for f in binding.features]
        self.assertTrue(set(fields).isdisjoint({"readmitted", "encounter_id",
                                               "patient_nbr", e.DISPOSITION}))
        index = fields.index("time_in_hospital")
        calls = []

        def learn(rows, config):
            calls.append(1)
            return {"total": [sum(int(row[index]) for row in rows)]}

        def apply(row, params, config):
            return int(row[index]) > params["total"][0]

        op = Operation(binding, "fixture", "1", {}, learn, apply)
        state = session.fit(op)
        original = self.tags["readmission"]
        for row, tag in zip(self.rows["readmission"], original, strict=True):
            if tag in (2, 3):
                row["time_in_hospital"] = "999999999"
        self.write_source("readmission")
        with self.assertRaises(BoundaryError):
            session.fit(op)
        # Separate synthetic snapshot. Never replace the project freeze.
        self.freeze()
        self.assertEqual(self.tags["readmission"], original)
        other = b.VerifiedPartitions(self.root)
        new_op = replace(op, binding=other.binding("readmission"))
        fitted = other.fit(new_op)
        self.assertEqual(state.parameters, fitted.parameters)
        self.assertEqual(fitted.parameters["total"], (20,))
        for part in ("validation", "testing"):
            with self.assertRaises(BoundaryError):
                other.fit(new_op, partition=part)
            with self.assertRaises(BoundaryError):
                other.transform(new_op, state, part)
            self.assertEqual(list(other.transform(new_op, fitted, part)), [True, True])
        with self.assertRaises(TypeError):
            fitted.parameters["total"][0] = 0
        self.assertEqual(fitted.parameters, state.parameters)
        self.assertEqual(len(calls), 2)

    def test_invalid_schema_even_after_fixture_digest_update(self):
        self.rows["heart"][0]["ca"] = "invalid"
        self.write_source("heart")
        with self.assertRaises(ingestion.SourceError):
            e.run(self.root)

    def test_stale_source_rejected_on_replay(self):
        self.files["diabetes"][0].write_text("invalid")
        with self.assertRaises(ingestion.SourceError):
            b.VerifiedPartitions(self.root)

    def test_tampered_manifest_rejected_before_access(self):
        manifest = json.loads(self.freeze_path.read_text())
        manifest["studies"]["heart"]["partitions"]["testing"]["records"] += 1
        self.freeze_path.write_text(json.dumps(manifest))
        with self.assertRaises(ingestion.SourceError):
            b.VerifiedPartitions(self.root)
