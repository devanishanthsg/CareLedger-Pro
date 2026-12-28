"""Synthetic selection only. Historical checks read immutable Git bytes."""
from contextlib import contextmanager
import json
import unittest
from unittest.mock import patch

import numpy as np
import test_preprocessing_integration as fixtures
from test_diabetes_integration import historical_bytes, verify_sources

from machine_learning.experiments import readmission_selection as s


def synthetic():
    y = np.tile([0, 0, 1], 9)
    groups = np.repeat(np.arange(9), 3)
    x = np.random.default_rng(21).random((27, 25), dtype=np.float32)
    return [x[:, :13], x], y, groups


class ReadmissionSelection(unittest.TestCase):
    def test_task02_history(self):
        record = json.loads(historical_bytes(s.BASE, "docs/m06/synthetic-training-verification.json"))
        self.assertEqual(len(record["m06_source_sha256"]), 16)
        verify_sources(record["m06_source_sha256"], s.BASE)

    def test_grid(self):
        self.assertEqual([(key, c.eta0, c.alpha, c.epochs, c.seed, c.threshold) for key, c in s.GRID.items()],
                         [(key, rate, alpha, 10, 42, .5) for key, rate, alpha in
                          (("R01", .001, .0001), ("R02", .001, .001),
                           ("R03", .01, .0001), ("R04", .01, .001))])

    def test_extraction(self):
        fixture = fixtures.SyntheticWorkflow()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        session = s.VerifiedPartitions(fixture.root)
        with patch.object(session, "grouped_training", wraps=session.grouped_training) as stream:
            matrices, y, groups = s.extract(session)
            stream.assert_called_once_with(session.binding("readmission"), s.r.EXPANDED.inputs)
        self.assertEqual([x.shape for x in matrices], [(10, 13), (10, 25)])
        np.testing.assert_array_equal(matrices[0], matrices[1][:, :13])
        self.assertEqual(len(set(groups)), 5)
        for group in set(groups):
            self.assertEqual(set(y[groups == group]), {0, 1})
        matrices[0][0, 0] += 1
        with self.assertRaises(ValueError):
            s.experiment(matrices, y, groups)
        for part in ("validation", "testing", "all"):
            with self.assertRaises(ValueError):
                s.extract(session, part)

    def test_failed_exit_prevents_fitting(self):
        @contextmanager
        def interrupted(*args):
            yield iter(())
            raise ValueError("failed final verification")

        with patch.object(s, "provenance", return_value=dict(assignment_sha256="fixture", sources={})), \
                patch.object(s, "VerifiedPartitions") as sessions, patch.object(s, "experiment") as fit:
            session = sessions.return_value
            session.binding.return_value.counts = (64786, 12957, 12959)
            session.binding.return_value.assignment_sha256 = "fixture"
            session.grouped_training = interrupted
            with self.assertRaisesRegex(ValueError, "failed final verification"):
                s.run(None)
            fit.assert_not_called()

    def test_schedule(self):
        _, y, groups = synthetic()
        folds, sizes = s.schedule(y, groups)
        self.assertEqual(sum(row["held_out"]["patients"] for row in sizes), 9)
        self.assertEqual(sum(row["held_out"]["n"] for row in sizes), 27)
        for pair, repeat in zip(folds, s.schedule(y, groups)[0], strict=True):
            fit, test = pair
            self.assertFalse(set(groups[fit]) & set(groups[test]))
            for group in set(groups[test]):
                self.assertEqual(set(y[test][groups[test] == group]), {0, 1})
            for a, b in zip(pair, repeat, strict=True):
                np.testing.assert_array_equal(a, b)
        for schedule, labels, tokens in ((folds, y, np.zeros_like(groups)), (folds, np.zeros_like(y), groups),
                                         ([folds[0]]*3, y, groups), (folds[:-1], y, groups)):
            with self.assertRaises(ValueError):
                s.audit(schedule, labels, tokens)

    def test_selection(self):
        def candidate(ap):
            rows = [dict(fold=i, metrics={s.AP: ap}) for i in (1, 2, 3)]
            return dict(folds=rows, summary=s.summarize(rows))

        candidates = {k: candidate(.5) for k in s.GRID}
        self.assertEqual(s.select(candidates)["id"], "R02")
        candidates["R03"] = candidate(float(np.nextafter(.5, 1.)))
        self.assertEqual(s.select(candidates)["id"], "R03")
        candidates["R04"] = candidate(None)
        with self.assertRaises(ValueError):
            s.select(candidates)

    def test_aggregation(self):
        self.assertEqual(s.stats([1., None, 3.]), dict(defined=2, mean=2., sample_sd=2**.5,
                                                       minimum=1., maximum=3.))
        def group(v):
            rows = [dict(n=2, fold=i, metrics={"precision": value}) for i, value in enumerate(v, 1)]
            return dict(folds=rows, summary=s.summarize(rows))

        pair = s.paired(group([None, .5, .25]), group([.5, None, .75]))["precision"]
        self.assertEqual([row["difference"] for row in pair["folds"]], [None, None, .5])
        self.assertEqual(pair["summary"]["mean"], .5)
        self.assertIsNone(pair["summary"]["sample_sd"])

    def test_budget_and_pairing(self):
        xs, y, groups = synthetic()
        train = s.logistic.train
        calls = []

        def checked(spec, initial, x, labels, *, sample_weight):
            self.assertFalse(any(a.any() for a in initial.extract()))
            if sample_weight is not None:
                expected = len(labels)/(2*np.bincount(labels))
                np.testing.assert_array_equal(sample_weight, expected[labels])
            calls.append((spec, initial.config, x.copy(), labels.copy(), sample_weight is not None))
            return train(spec, initial, x, labels, sample_weight=sample_weight)

        with patch.object(s.logistic, "train", side_effect=checked), \
                patch.object(s, "DummyClassifier", wraps=s.DummyClassifier) as dummy:
            result = s.experiment(xs, y, groups)
        self.assertEqual(dummy.call_count, 6)
        self.assertEqual([c[-1] for c in calls], [False]*24 + [True]*6)
        self.assertEqual(result["totals"], dict(primary=24, dummy=6, weighted=6, passes=300))
        result["provenance"] = {}
        locked = s.lock(result)
        for i, (name, choice) in enumerate(locked["selections"].items()):
            self.assertEqual(choice, s.select(result["contexts"][name]))
            offset = 12*i + 3*list(s.GRID).index(choice["id"])
            for j in range(3):
                first, second = calls[offset+j], calls[24+3*i+j]
                self.assertEqual(first[:2], second[:2])
                for k in (2, 3):
                    np.testing.assert_array_equal(first[k], second[k])
        payload = json.dumps(result, allow_nan=False)
        for key in ("patient_nbr", "group_token", "predictions", "labels", "coef", "indices", "intercept"):
            self.assertNotIn(f'"{key}":', payload)
        result["sensitivity"].clear()
        self.assertEqual(locked, s.lock(result))
