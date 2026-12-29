"""No genuine data, numerical fitting or historical matrix replay."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from federated_learning import heart_smoke as smoke
from federated_learning import local_training as local
from machine_learning.models.state import State


class History(TestCase):
    def test_task03_sources(self):
        revision = "228e06f87f99d222d7f2524f381393f37db4eaea"

        def blob(path):
            return check_output(["git", "--no-replace-objects", "show", revision + ":" + path],
                                cwd=smoke._PROJECT)

        path = "docs/m08/synthetic-training-verification.json"
        self.assertEqual(blob(path), (smoke._PROJECT / path).read_bytes())
        hashes = json.loads(blob(path))["source_sha256"]
        self.assertEqual(set(hashes), {"federated_learning/local_training.py", "tests/test_local_training.py"})
        for name, digest in hashes.items():
            self.assertEqual(sha256(blob(name)).hexdigest(), digest)


class Admission(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "attempt.json"
        self.use(patch.object(smoke, "_RECEIPT", self.path))
        self.use(patch.object(smoke, "_peak", return_value=1024))
        self.prepare = self.use(patch.object(smoke, "_prepare", side_effect=self.fixture))
        self.fit = self.use(patch.object(local.SGDClassifier, "fit", autospec=True))

    def use(self, mock):
        self.addCleanup(mock.stop)
        return mock.start()

    @staticmethod
    def fixture(client):
        return client._prepare("iid-proxy", smoke.source.heart.MINIMAL, 72,
                               np.zeros((72, 6), np.float32), np.arange(72, dtype=np.uint8) % 2,
                               population="verified-training")

    def test_no_implicit_approval(self):
        with self.assertRaises(PermissionError):
            smoke.run()
        self.prepare.assert_not_called()
        self.fit.assert_not_called()

    def test_wrong_context_and_training_boundary(self):
        client = smoke.HospitalClient("sim-a")
        self.addCleanup(client.close)
        permit = smoke._Permit(client, approved=True)
        op = permit.operation
        for change in (dict(site="sim-b"), dict(site="sim-c"), dict(scenario="quantity-skew"),
                       dict(round_number=1), dict(parent_sha256="0"*64),
                       dict(policy=smoke.Policy.reference("diabetes-expanded-v2")),
                       dict(policy=smoke.Policy.reference("heart-expanded-v2"))):
            with self.assertRaises(ValueError):
                permit.authorize(client, permit.scope, replace(op, **change))
        with self.assertRaises(ValueError):
            replace(op.policy, local_epochs=2)
        for partition in ("validation", "testing"):
            with self.assertRaises(PermissionError):
                client.dataset(permit.scope, partition=partition)
        for n in (71, 73):
            with self.assertRaises(ValueError):
                permit._reserve(op, n)
        with self.assertRaises(ValueError):
            local.train_local(client, permit.scope, b"", op, trusted=op,
                              synthetic=True, budget=local.Budget())
        self.assertFalse(self.path.exists())
        self.fit.assert_not_called()

    def test_state_bounds_and_parent_copies(self):
        parent = smoke.initialize(smoke._identity().policy)
        data = smoke.wire.dumps(parent)
        w, b = parent.extract()
        w.fill(np.inf)
        for bad in (w, np.zeros((1, 7))):
            with self.assertRaises(ValueError):
                State(parent.spec, parent.config, bad, b)
        self.assertEqual(smoke.wire.dumps(parent), data)

    def test_failed_fit_consumes_even_across_restart(self):
        def fail(*args, **kwargs):
            self.assertEqual(json.loads(self.path.read_bytes())["authorization"], "consumed")
            raise ArithmeticError

        self.fit.side_effect = fail
        with self.assertRaisesRegex(RuntimeError, "optimizer failed"):
            smoke.run(approved=True)
        with self.assertRaises(ValueError):
            smoke.run(approved=True)
        self.fit.assert_called_once()
        self.prepare.assert_called_once()
        self.assertFalse(json.loads(self.path.read_bytes())["verified"])

    def test_competing_reservations(self):
        clients = [smoke.HospitalClient("sim-a") for _ in range(2)]
        for client in clients:
            self.addCleanup(client.close)
        first, second = [smoke._Permit(c, approved=True) for c in clients]
        first._reserve(first.operation, 72)
        self.addCleanup(first.receipt.close)
        with self.assertRaises(FileExistsError):
            second._reserve(second.operation, 72)
        self.fit.assert_not_called()

    def test_mocked_visit_accounting(self):
        def simulate(model, x, y, *, coef_init, intercept_init):
            self.assertEqual((x.shape, y.shape, model.max_iter), ((72, 6), (72,), 1))
            model.n_iter_, model.t_, model.classes_ = 1, 73, np.array([0, 1])
            model.coef_, model.intercept_ = coef_init + 1, intercept_init

        self.fit.side_effect = simulate
        smoke.run(approved=True)
        evidence = json.loads(self.path.read_bytes())
        self.assertEqual((evidence["fits"], evidence["visits"], evidence["verified"]), (1, 72, True))
        self.fit.assert_called_once()
