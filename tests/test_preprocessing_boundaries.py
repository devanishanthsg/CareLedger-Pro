"""Synthetic workflow tests. Replace only the file and replay infrastructure."""
from dataclasses import replace
from hashlib import sha256
import io
import json
from contextlib import redirect_stdout
import unittest
from unittest.mock import patch

from machine_learning.preprocessing import boundaries as b
from machine_learning.preprocessing.schemas import SCHEMAS
from machine_learning.preprocessing.transformation_state import BoundaryError, Operation


def learn(records, config):
    values = [row[0] for row in records]
    return {"sum": sum(int(v) for v in values if v != "?"),
            "levels": sorted(set(values)), "missing": values.count("?")}


def apply(row, params, config):
    return row[0] in params["levels"]


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.tags = {key: bytes([1, 0, 2, 3, 1]) for key in SCHEMAS}
        self.data = {}
        for name, schema in SCHEMAS.items():
            self.data[name] = []
            for value in ("2", "5000", "8", "9", "3"):
                row = {field: value for field in schema.fields}
                row.update({field: "private" for field in schema.identifiers})
                row[schema.target] = "label"
                row["discharge_disposition_id"] = "restricted"
                self.data[name].append(tuple(row[f] for f in schema.fields))
        digests = {k: sha256(tags).hexdigest() for k, tags in self.tags.items()}
        self.frozen = dict(version="M02-05.1", eligibility="M02-04.1", seed=42,
                           source_sha256={"fixture": "test"}, studies={
                               k: dict(assignment_sha256=digests[k], eligible=4, excluded=1,
                                       partitions={p: {"records": n} for p, n in
                                                   zip(b.PARTS, (2, 1, 1))})
                               for k in self.tags})
        self.enterContext(patch.object(b, "PINNED", digests))
        self.enterContext(patch("pathlib.Path.read_bytes",
                                side_effect=lambda: json.dumps(self.frozen).encode()))
        self.replay = self.enterContext(patch.object(b.partitioning, "replay",
                                                      return_value=(self.tags, {})))
        self.enterContext(patch.object(b, "sources", return_value={}))
        self.hashes = self.enterContext(patch.object(b, "fingerprints",
                                                     return_value={"fixture": "test"}))
        self.enterContext(patch.object(b, "read_study",
                                       side_effect=lambda root, name: iter(self.data[name])))
        self.session = b.VerifiedPartitions(".")
        self.bound = self.session.binding("heart")
        self.op = Operation(self.bound, "synthetic", "1", {}, learn, apply)

    def test_training_only_and_exclusion(self):
        state = self.session.fit(self.op)
        self.assertEqual(state.parameters["sum"], 5)
        self.assertEqual(state.training_count, 2)
        self.assertEqual(state.fit_partition, "training")
        self.assertEqual(state.parameters["levels"], ("2", "3"))
        self.assertEqual(self.session.fit(self.op), state)

    def test_cannot_supply_records(self):
        with self.assertRaises(TypeError):
            self.session.fit(self.op, self.data["heart"])
        with self.assertRaises(BoundaryError):
            self.session.fit(self.data["heart"])

    def test_partition_rejections(self):
        for key in ("validation", "testing", "all", "excluded", ("training", "testing"),
                    0, 1, -1, True, None, "", "train", self.data["heart"]):
            with self.subTest(key=type(key)), self.assertRaises(BoundaryError):
                self.session.fit(self.op, partition=key)

    def test_bad_access(self):
        with self.assertRaises(BoundaryError):
            self.session.predictors(self.bound, "invalid")
        with self.assertRaises(BoundaryError):
            self.session.binding("unrecognized")

    def test_forged_binding(self):
        for changes in ({}, {"study": "diabetes"}, {"schema_version": "wrong"},
                        {"split": "other"}, {"eligibility": "old"}, {"sources": ()},
                        {"assignment_sha256": "wrong"}, {"features": self.bound.features[::-1]}):
            other = replace(self.op, binding=replace(self.bound, **changes))
            with self.assertRaises(BoundaryError):
                self.session.fit(other)

    def test_other_session_rejected(self):
        with self.assertRaises(BoundaryError):
            b.VerifiedPartitions(".").fit(self.op)

    def test_membership_rejected(self):
        for bad in (b"", bytes([1, 1, 2, 3, 0]), bytes([4, 0, 2, 3, 1])):
            self.tags["heart"] = bad
            with self.assertRaises(BoundaryError):
                b.VerifiedPartitions(".")

    def test_source_mismatch(self):
        self.hashes.return_value = {"fixture": "changed"}
        with self.assertRaises(BoundaryError):
            self.session.fit(self.op)

    def test_manifest_change(self):
        self.frozen["seed"] += 1
        with self.assertRaises(BoundaryError):
            self.session.fit(self.op)

    def test_short_or_extra_stream(self):
        original = self.data["heart"]
        for changed in ([], original[:-1], original + original[:1]):
            self.data["heart"] = changed
            with self.assertRaises(ValueError):
                self.session.fit(self.op)

    def test_partial_fit_rejected(self):
        with self.assertRaises(BoundaryError):
            self.session.fit(replace(self.op, learn=lambda rows, config: next(rows)))

    def test_held_out_changes(self):
        initial = self.session.fit(self.op)
        for index, part in ((2, "validation"), (3, "testing")):
            for token in ("9999999999", "unseen", "?"):
                self.data["heart"][index] = (token,)*13 + ("changed-outcome",)
                self.assertEqual(self.session.fit(self.op), initial)
                self.assertEqual(list(self.session.transform(self.op, initial, part)), [False])
                self.assertEqual(initial.parameters["levels"], ("2", "3"))
                self.assertEqual(initial.parameters["missing"], 0)

    def test_training_changes(self):
        initial = self.session.fit(self.op)
        self.data["heart"][0] = ("12",)*13 + ("label",)
        self.assertNotEqual(self.session.fit(self.op).parameters, initial.parameters)

    def test_unfitted_and_forged_state(self):
        state = self.session.fit(self.op)
        for bad in (None, {}, replace(state), replace(state, parameters={"sum": 100})):
            with self.assertRaises(BoundaryError):
                self.session.transform(self.op, bad, "testing")

    def test_other_operation_or_dataset(self):
        state = self.session.fit(self.op)
        for op in (replace(self.op, version="2"),
                   replace(self.op, binding=self.session.binding("diabetes")),
                   replace(self.op, binding=replace(self.bound, features=self.bound.features[::-1]))):
            with self.assertRaises(BoundaryError):
                self.session.transform(op, state, "validation")

    def test_no_refit_or_reallocation(self):
        calls = []
        op = replace(self.op, learn=lambda rows, cfg: calls.append(1) or learn(rows, cfg))
        state = self.session.fit(op)
        for part in b.PARTS:
            list(self.session.transform(op, state, part))
        self.assertEqual(calls, [1])
        self.replay.assert_called_once()

    def test_separation_and_immutability(self):
        for name, width in (("heart", 13), ("diabetes", 21), ("readmission", 46)):
            binding = self.session.binding(name)
            fields = {f[0] for f in binding.features}
            blocked = {"patient_nbr", "encounter_id", "discharge_disposition_id",
                       "readmitted", "num", "Diabetes_012", "partition", "group",
                       "binary_outcome", "membership"}
            self.assertTrue(fields.isdisjoint(blocked))
            original = tuple(self.data[name])
            captured = []

            def inspect(rows, config):
                captured.extend(rows)
                return len(captured)

            self.session.fit(replace(self.op, binding=binding, learn=inspect))
            self.assertEqual(captured, [("2",)*width, ("3",)*width])
            self.assertEqual(tuple(self.data[name]), original)

    def test_no_output_or_persistence(self):
        output = io.StringIO()
        with patch("builtins.open", side_effect=AssertionError), \
                patch("io.open", side_effect=AssertionError), redirect_stdout(output):
            state = self.session.fit(self.op)
            list(self.session.transform(self.op, state, "testing"))
        self.assertEqual(output.getvalue(), "")
        self.assertNotIn("levels", repr(state))
