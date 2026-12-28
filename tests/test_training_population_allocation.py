"""Synthetic training access doubles only."""
from contextlib import contextmanager
from dataclasses import replace
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from federated_learning import training_population_allocation as a


class Session:
    complete = False
    abort = False

    def binding(self, task):
        return SimpleNamespace(study=task, counts=(60,),
                               features=a.boundaries.definitions(a.boundaries.SCHEMAS[task]))

    def supervised(self, binding, partition, inputs):
        if partition != "training" or inputs != a.boundaries.SCHEMAS[binding.study].candidates:
            raise AssertionError
        for i in range(30):
            for y in (0, 1):
                yield ("0",)*(len(inputs)-1) + (str(i),), y
        self.complete = True
        if self.abort:
            raise ValueError

    @contextmanager
    def grouped_training(self, binding, inputs):
        if inputs != a.readmission.EXPANDED.inputs:
            raise AssertionError
        yield (((), y, 998800+i) for i in range(30) for y in (0, 1))
        self.complete = True
        if self.abort:
            raise ValueError


class TrainingTests(TestCase):
    expected = dict(records=60, groups=30, negative=30, positive=30)

    def test_authorization(self):
        with patch.object(a.boundaries, "VerifiedPartitions") as constructor:
            for flag in (False, 1, None):
                with self.assertRaises(PermissionError):
                    a.run(None, approved=flag)
            constructor.assert_not_called()

    def test_training_only_and_wrong_task(self):
        session = Session()
        for part in ("testing", "validation"):
            with self.assertRaises(ValueError):
                a._collect(session, "heart", self.expected, partition=part)
        with patch.object(session, "binding", return_value=session.binding("diabetes")):
            with self.assertRaises(ValueError):
                a._collect(session, "heart", self.expected)

    def test_completion_and_failed_exit(self):
        for task in a.CONTEXTS:
            session = Session()
            groups = a._collect(session, task, self.expected)
            self.assertTrue(session.complete)
            self.assertEqual(groups, tuple(a.engine.Group(f"g{i}", 1, 1) for i in range(30)))
            session.abort = True
            with self.assertRaises(ValueError):
                a._collect(session, task, self.expected)

    def test_missing_counts_and_invalid_stream(self):
        for key in self.expected:
            with self.assertRaises(ValueError):
                a._collect(Session(), "heart", self.expected | {key: 29})
        for rows in ([], [(("0",)*13, True)], [((), 1)]):
            with patch.object(Session, "supervised", return_value=rows):
                with self.assertRaises(ValueError):
                    a._collect(Session(), "heart", self.expected)

    def test_replay_and_temporary_keys(self):
        groups = a._collect(Session(), "readmission", self.expected)
        for scenario in a.SCENARIOS:
            rows = a._scenario(groups, scenario)
            self.assertEqual(rows, a._scenario(tuple(reversed(groups)), scenario))
            self.assertNotIn("998800", str(rows))
            self.assertNotIn("token", str(rows))

    def test_corrupted_results(self):
        groups = a._collect(Session(), "heart", self.expected)
        result = a.engine.allocate(groups, "iid-proxy")
        for pairs in (result.membership[1:], result.membership + result.membership[:1]):
            with self.assertRaises(ValueError):
                a._audit(groups, result.scenario, replace(result, membership=pairs))
        bad = replace(result.summaries[0], positive=0)
        with self.assertRaises(ValueError):
            a._audit(groups, result.scenario, replace(result, summaries=(bad,)+result.summaries[1:]))

    def test_tolerance_failure(self):
        groups = tuple(a.engine.Group(f"g{i}", 1, 1) for i in range(30))
        result = a.engine.allocate(groups, "iid-proxy")
        with self.assertRaises(a.engine.Unsatisfied):
            a._audit(groups, "quantity-skew", result)

    def test_shared_contexts_and_public_boundary(self):
        manifest, names = a._metadata()
        session = Session()
        def binding(task):
            return SimpleNamespace(assignment_sha256=manifest["studies"][task]["assignment_sha256"],
                                   sources=manifest["source_sha256"])
        groups = a._collect(session, "heart", self.expected)
        with patch.object(a.boundaries, "VerifiedPartitions", return_value=session), \
                patch.object(session, "binding", side_effect=binding), \
                patch.object(a, "_collect", return_value=groups) as collect, \
                patch.object(a, "_scenario", wraps=a._scenario) as scenario:
            evidence = a.run(None, approved=True)
        self.assertEqual(collect.call_count, 3)
        self.assertEqual(scenario.call_count, 6)
        for task, study in evidence["studies"].items():
            self.assertEqual(study["contexts"], names[task])
            self.assertEqual(len(names[task]), 1 if task == "diabetes" else 2)
        evidence["private"] = "secret-marker"
        public = a.public_status(evidence)
        self.assertEqual(public["verified"], 6)
        self.assertFalse({"studies", "sites", "private", "membership"} & public.keys())
        evidence["studies"]["heart"]["cases"]["iid-proxy"]["sites"][0]["accepted"] = False
        with self.assertRaises(ValueError):
            a.public_status(evidence)
