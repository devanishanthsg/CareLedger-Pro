"""Only generated fixture sources go through the real M02 verification workflow."""
from dataclasses import replace
import unittest

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold
import test_preprocessing_integration as fixtures

from machine_learning.feature_engineering import readmission as r
from machine_learning.preprocessing import boundaries as b


def check_schedule(schedule, y, groups):
    held = []
    for fit, test in schedule:
        if (set(groups[fit]) & set(groups[test]) or set(y[fit]) != {0, 1}
                or set(y[test]) != {0, 1} or sorted([*fit, *test]) != list(range(len(y)))):
            raise ValueError("Invalid synthetic split")
        held.extend(test)
    if len(schedule) != 3 or sorted(held) != list(range(len(y))):
        raise ValueError("Incomplete coverage")


class GroupedAccess(unittest.TestCase):
    def setUp(self):
        f = self.fixture = fixtures.SyntheticWorkflow()
        self.addCleanup(f.doCleanups)
        f.setUp()
        rows = f.rows[r.TASK]
        rows[:14] = rows[:14:2] + rows[1:14:2]
        for i, row in enumerate(rows):
            row["number_outpatient"] = str(i)
        f.write_source(r.TASK)
        f.freeze()
        self.session = b.VerifiedPartitions(f.root)
        self.binding = self.session.binding(r.TASK)

    def collect(self, inputs=r.EXPANDED.inputs):
        with self.session.grouped_training(self.binding, inputs) as rows:
            return list(rows)

    def test_alignment(self):
        f = self.fixture
        expected = [row for row, tag in zip(f.rows[r.TASK], f.tags[r.TASK], strict=True) if tag == 1]
        self.assertEqual(len(expected), 10)
        for spec in (r.MINIMAL, r.EXPANDED):
            seen = {}
            actual = self.collect(spec.inputs)
            for (values, label, token), row in zip(actual, expected, strict=True):
                self.assertEqual(values, tuple(row[k] for k in spec.inputs))
                self.assertEqual(label, int(row["readmitted"] == "<30"))
                self.assertEqual(token, seen.setdefault(row["patient_nbr"], len(seen)))
                self.assertTrue({row["patient_nbr"], row["encounter_id"]}.isdisjoint(values))
            self.assertEqual(len(seen), 5)
            self.assertEqual([(x, y) for x, y, _ in actual],
                             list(self.session.supervised(self.binding, "training", spec.inputs)))

    def test_denied(self):
        other = b.VerifiedPartitions(self.fixture.root)
        for binding in (other.binding(r.TASK), replace(self.binding), self.session.binding("heart"),
                        self.session.binding("diabetes"), {}, replace(self.binding, study="invalid")):
            with self.assertRaises(b.BoundaryError), self.session.grouped_training(binding, r.MINIMAL.inputs):
                self.fail()
        for bad in ((), list(r.MINIMAL.inputs), r.MINIMAL.inputs[::-1], ("age",),
                    *(r.MINIMAL.inputs + (k,) for k in ("patient_nbr", "encounter_id", "readmitted",
                                                        "diag_1", "discharge_disposition_id", "partition"))):
            with self.assertRaises(b.BoundaryError):
                self.collect(bad)
        for part in ("validation", "testing", "all", ("training", "testing")):
            with self.assertRaises(TypeError):
                self.session.grouped_training(self.binding, r.MINIMAL.inputs, partition=part).__enter__()

    def test_incomplete(self):
        for amount in (0, 1, 10):
            with self.assertRaises(b.BoundaryError):
                with self.session.grouped_training(self.binding, r.MINIMAL.inputs) as rows:
                    for _ in range(amount):
                        next(rows)
            self.assertEqual(list(rows), [])
        with self.assertRaises(b.BoundaryError):
            with self.session.grouped_training(self.binding, r.MINIMAL.inputs) as rows:
                for _ in rows:
                    break

    def test_manifest_at_exit(self):
        with self.assertRaises(b.BoundaryError):
            with self.session.grouped_training(self.binding, r.MINIMAL.inputs) as rows:
                list(rows)
                self.fixture.freeze_path.write_bytes(b"{}")

    def test_source(self):
        self.fixture.files[r.TASK][0].write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.collect()

    def test_membership(self):
        self.session._tags = {**self.fixture.tags, r.TASK: self.fixture.tags[r.TASK][::-1]}
        with self.assertRaises(b.BoundaryError):
            self.collect()

    def test_grouped_folds(self):
        data = self.collect()
        y = np.array([label for _, label, _ in data])
        groups = np.array([token for _, _, token in data])
        self.assertEqual(len(set(groups)), 5)
        for group in set(groups):
            self.assertEqual(set(y[groups == group]), {0, 1})
        matrices = []
        for spec in (r.MINIMAL, r.EXPANDED):
            matrices.append(np.stack([r.transform(spec, dict(zip(spec.inputs, values[:len(spec.inputs)], strict=True)))
                                      for values, _, _ in data]))
        self.assertEqual([x.shape for x in matrices], [(10, 13), (10, 25)])
        np.testing.assert_array_equal(matrices[0], matrices[1][:, :13])

        def folds(x):
            return list(StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=314159).split(x, y, groups))

        schedule = folds(matrices[0])
        check_schedule(schedule, y, groups)
        for x in matrices:
            for pair, again in zip(schedule, folds(x), strict=True):
                for indices, repeat in zip(pair, again, strict=True):
                    np.testing.assert_array_equal(indices, repeat)
        for labels, tokens in ((y, np.zeros_like(groups)), (np.zeros_like(y), groups)):
            with self.assertRaises(ValueError):
                check_schedule(schedule, labels, tokens)
        with self.assertRaises(ValueError):
            check_schedule(schedule[:-1], y, groups)
