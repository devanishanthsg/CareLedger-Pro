"""Synthetic alignment fixtures only. No filesystem population access."""
from contextlib import contextmanager
from dataclasses import asdict
import json
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from federated_learning import scoped_dataset as d


class Synthetic:
    abort = False
    calls = 0

    def binding(self, task):
        return SimpleNamespace(study=task, counts=(60,),
                               features=d.source.boundaries.definitions(d.source.boundaries.SCHEMAS[task]))

    def supervised(self, binding, partition, inputs):
        self.calls += 1
        if partition != "training":
            raise AssertionError
        for i in range(30):
            values = dict(BMI=str(20+i), Age="1", age=str(20+i), cp="1", trestbps="110",
                          chol="150", thalach="120", slope="1")
            for label in (0, 1):
                yield tuple(values.get(k, "0") for k in inputs), label
        if self.abort:
            raise ValueError

    @contextmanager
    def grouped_training(self, binding, inputs):
        self.calls += 1
        def rows():
            for i in range(30):
                values = dict(age="[20-30)", time_in_hospital="1", number_outpatient=str(i),
                              max_glu_serum="None", A1Cresult="None")
                for label in (0, 1):
                    yield tuple(values.get(k, "0") for k in inputs), label, 900000+i
        yield rows()
        if self.abort:
            raise ValueError


class SyntheticScopeTests(TestCase):
    expected = dict(records=60, groups=30, positive=30, negative=30)

    def test_all_scopes(self):
        seen = set()
        for task in d.source.CONTEXTS:
            session = Synthetic()
            data = d._buffers(session, task, self.expected)
            for scenario in d.source.SCENARIOS:
                membership = d._membership(data[-1], scenario, None)
                views = {}
                def inspect(client, scope):
                    x, y = client.dataset(scope)
                    seen.add((scope.feature, scope.site, scope.scenario))
                    self.assertNotIn("90000", repr(scope))
                    self.assertNotIn("group", str(client.metadata()))
                    self.assertEqual(x.dtype, np.float32)
                    self.assertEqual(y.dtype, np.uint8)
                    self.assertEqual(x.shape, (scope.count, scope.width))
                    np.testing.assert_array_equal(y, np.tile([0, 1], len(y)//2))
                    np.testing.assert_array_equal(x[::2], x[1::2])
                    if scope.site in views:
                        small, labels = views[scope.site]
                        np.testing.assert_array_equal(small, x[:, :small.shape[1]])
                        np.testing.assert_array_equal(labels, y)
                    views[scope.site] = x, y
                d._visit(task, scenario, data, membership, inspect, "synthetic")
                self.assertEqual(sum(len(y) for _, y in views.values()), 60)
                self.assertEqual(len(set().union(*[set(map(bytes, x)) for x, _ in views.values()])), 30)
            self.assertEqual(session.calls, 1)
        self.assertEqual(len(seen), 30)

    def test_completion_and_wrong_counts(self):
        for task in d.source.CONTEXTS:
            session = Synthetic()
            session.abort = True
            with self.assertRaises(ValueError):
                d._buffers(session, task, self.expected)
            with self.assertRaises(ValueError):
                d._buffers(Synthetic(), task, self.expected | dict(groups=29))

    def test_receipt_mismatch(self):
        groups = d._buffers(Synthetic(), "heart", self.expected)[-1]
        rows = d._membership(groups, "iid-proxy", None)[1]
        prior = json.loads(json.dumps([dict(asdict(r), accepted=True, both_classes=True)
                                       for r in rows], default=str))
        d._membership(groups, "iid-proxy", prior)
        prior[0]["positive"] += 1
        with self.assertRaises(ValueError):
            d._membership(groups, "iid-proxy", prior)

    def test_callback_failure_closes(self):
        data = d._buffers(Synthetic(), "diabetes", self.expected)
        membership = d._membership(data[-1], "iid-proxy", None)
        retained = []
        def fail(client, scope):
            retained.append((client, scope))
            raise RuntimeError
        with self.assertRaises(RuntimeError):
            d._visit("diabetes", "iid-proxy", data, membership, fail, "synthetic")
        client, scope = retained[0]
        with self.assertRaises(PermissionError):
            client.dataset(scope)

    def test_gate_precedes_io(self):
        with patch.object(d.Path, "read_bytes") as read:
            for flag in (None, False, 1, "approved"):
                with self.assertRaises(PermissionError):
                    d.verify_training(approved=flag)
            read.assert_not_called()
