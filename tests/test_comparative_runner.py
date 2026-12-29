"""Non-fitting provider checks separate from the bounded integration."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from experiments import comparative_runner as runner
from experiments.synthetic_integration import APPROVED
from federated_learning.experiment_authorization import Plan, STEPS, _issue
from federated_learning.experiment_budget import Ledger


class RunnerTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        plan = Plan()
        self.book = Ledger(Path(temp.name), plan, _issue(plan, APPROVED), create=True)
        self.provider = runner.SyntheticProvider()
        self.zero = runner.initial_record(runner.Lineage("test", "iid-proxy", runner.PROFILE))

    def advance_to(self, index):
        for step in STEPS[:index]:
            with self.book.reserve(step) as token:
                token.claim(step.action, (step.arm,))

    def test_fixture_partitions(self):
        for scenario in runner.COUNTS:
            sets = [runner._site_range(s) for s in STEPS if s.scenario == scenario
                    and s.arm == "local" and s.action == "fit" and s.round == 1]
            self.assertEqual([i for start, n in sets for i in range(start, start+n)], list(range(60)))
            for start, n in sets:
                x, y = runner._grid(start, n)
                self.assertEqual(x.shape, (n, 6))
                self.assertEqual(sum(map(int, y)), n//2)
        self.assertLess(runner._grid(0, 60)[0][:, 0].max(), runner._grid(60, 12)[0][:, 0].min())

    def test_no_testing(self):
        self.advance_to(3)
        with self.assertRaises(PermissionError), self.book.reserve(STEPS[3]) as token:
            self.provider.score(token, self.zero.artifact.state(), partition="testing")

    def test_no_pool_substitution(self):
        self.advance_to(4)
        with self.assertRaises(PermissionError), self.book.reserve(STEPS[4]) as token:
            self.provider.central(token, self.zero.artifact.state())

    def test_score_boundary(self):
        self.advance_to(3)
        with self.book.reserve(STEPS[3]) as token:
            report = self.provider.score(token, self.zero.artifact.state())
        self.assertEqual(report["confusion"], [[0, 6], [0, 6]])
        self.assertEqual(report["metrics"]["average_precision"], 0.5)
        empty = runner.evaluate(np.array([0, 1]), np.zeros(2))
        self.assertIsNone(empty["metrics"]["precision"])
        self.assertIn("precision", empty["undefined"])

    def test_client_cleanup(self):
        self.advance_to(4)
        clients = []

        def fake(client, scope, payload, op, **kwargs):
            clients.append(client)
            self.assertEqual(self.book.snapshot()["status"], "reserved")
            self.assertEqual(scope.site, "sim-a")
            self.assertEqual(scope.count, 20)
            if len(clients) == 2:
                raise InterruptedError
            return runner.local_training.Result(op, self.zero.artifact.state(),
                                                self.zero.fingerprint, 20, 0.0)

        with patch.object(runner.local_training, "train_local", side_effect=fake):
            with self.book.reserve(STEPS[4]) as token:
                self.provider.hospital(token, self.zero.artifact.payload)
            with self.assertRaises(InterruptedError), self.book.reserve(STEPS[5]) as token:
                self.provider.hospital(token, self.zero.artifact.payload)
        self.assertEqual([c.state for c in clients], ["closed", "closed"])

    def test_publication_fault_accounting(self):
        index = next(i for i, s in enumerate(STEPS) if s.action == "publish")
        self.advance_to(index)
        with self.assertRaises(OSError), self.book.reserve(STEPS[index]) as token:
            token.claim("publish", ("federated",))
            raise OSError
        doc = self.book.snapshot()
        self.assertEqual((doc["status"], doc["remaining"]["reconstructions"]), ("failed", 15))
