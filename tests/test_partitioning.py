"""Synthetic groups only. No raw source files or persisted memberships."""
from dataclasses import replace
import hashlib
import json
import unittest
from unittest.mock import patch

import numpy as np

from machine_learning.preprocessing.grouping import Population
from machine_learning.preprocessing.ingestion import SourceError
from machine_learning.preprocessing.partitioning import (
    VERSION, assign, patient_check, reconcile, replay, verify_manifest,
)
from machine_learning.preprocessing.schemas import SCHEMAS


def synthetic(n=14):
    return Population(2*n+1, np.arange(1, 2*n+1), np.tile([0, 1], n),
                      np.repeat(np.arange(n), 2))


class PartitionTests(unittest.TestCase):
    def setUp(self):
        self.pop = synthetic()
        self.tags = np.repeat([1, 2, 3], [20, 4, 4])

    def test_deterministic(self):
        a, b = assign(self.pop), assign(synthetic())
        self.assertTrue(np.array_equal(a, b))
        self.assertEqual(reconcile(self.pop, a), reconcile(self.pop, b))

    def test_missing_assignment(self):
        with self.assertRaises(SourceError):
            reconcile(self.pop, self.tags[:-1])

    def test_duplicate_position(self):
        pos = self.pop.positions.copy()
        pos[1] = pos[0]
        with self.assertRaises(SourceError):
            reconcile(replace(self.pop, positions=pos), self.tags)

    def test_out_of_range(self):
        for index in (-1, self.pop.source_size):
            pos = self.pop.positions.copy()
            pos[0 if index < 0 else -1] = index
            with self.assertRaises(SourceError):
                reconcile(replace(self.pop, positions=pos), self.tags)

    def test_invalid_tag(self):
        for tag in (0, 4):
            self.tags[0] = tag
            with self.assertRaises(SourceError):
                reconcile(self.pop, self.tags)

    def test_group_crossing(self):
        self.tags[0] = 2
        with self.assertRaises(SourceError):
            reconcile(self.pop, self.tags)

    def test_class_absent(self):
        labels = self.pop.labels.copy()
        labels[-4:] = 0
        with self.assertRaises(SourceError):
            reconcile(replace(self.pop, labels=labels), self.tags)

    def test_small_supported(self):
        pop = synthetic(7)
        stats, _ = reconcile(pop, assign(pop))
        self.assertEqual(stats["mixed_groups"], 7)
        self.assertFalse(any(stats["overlaps"].values()))
        for part in stats["partitions"].values():
            self.assertGreater(min(part["negative"], part["positive"]), 0)

    def test_too_few_groups(self):
        with self.assertRaises(SourceError):
            assign(synthetic(6))

    def test_too_few_positive_groups(self):
        with self.assertRaises(SourceError):
            assign(replace(self.pop, labels=np.array([1]*4+[0]*24)))

    def test_reconciliation_and_digest(self):
        report, membership = reconcile(self.pop, self.tags)
        expected = bytes([0]+self.tags.tolist())
        self.assertEqual(membership, expected)
        self.assertEqual(report["assignment_sha256"], hashlib.sha256(expected).hexdigest())
        self.assertEqual(report["excluded"], 1)
        self.assertEqual(report["repeated_groups"], 14)
        self.assertEqual(sum(p["records"] for p in report["partitions"].values()), 28)
        self.assertEqual(sum(p["groups"] for p in report["partitions"].values()), 14)

    def test_patient_overlap_or_ineligible(self):
        fields = SCHEMAS["readmission"].fields
        row = tuple("1" for _ in fields)
        for tags in ([1, 2], [0, 1]):
            with self.assertRaises(SourceError):
                patient_check([row, row], tags)

    def test_manifest_mismatch(self):
        data = dict(version=VERSION, source_sha256="synthetic", assignment_sha256="a")
        verify_manifest(data, data.copy())
        for key in data:
            with self.assertRaises(SourceError):
                verify_manifest(data, {**data, key: "changed"})

    def test_manifest_replay(self):
        data = {"version": VERSION, "seed": 42}
        with patch("pathlib.Path.read_text", return_value=json.dumps(data)), \
                patch("machine_learning.preprocessing.partitioning.generate",
                      return_value=(data, {}, {})):
            self.assertEqual(replay("synthetic"), ({}, {}))

    def test_aggregate_only(self):
        with patch("builtins.open", side_effect=AssertionError), \
                patch("io.open", side_effect=AssertionError):
            report, _ = reconcile(self.pop, self.tags)
            payload = json.dumps(report)
        for key in ("patient_nbr", "encounter_id", "positions", "membership", "labels"):
            self.assertNotIn(key, payload)
        self.assertFalse(any(isinstance(v, list) for v in report.values()))
