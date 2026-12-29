"""No integrated run or optimizer entry in ledger tests."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from experiments.synthetic_integration import APPROVED, _consume
from federated_learning.experiment_authorization import Plan, STEPS, _issue, check
from federated_learning.experiment_budget import Ledger


class AuthorizationTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.plan = Plan()
        self.grant = _issue(self.plan, APPROVED)
        self.book = Ledger(self.root, self.plan, self.grant, create=True)

    def reopen(self):
        return Ledger(self.root, self.plan, self.grant)

    def test_identity(self):
        self.assertEqual(Plan().fingerprint, APPROVED)
        for fields in (dict(seed=True), dict(seed=41), dict(profile="unsupported"),
                       dict(population="genuine"), dict(experiment="../secret")):
            with self.assertRaisesRegex(PermissionError, "^experiment scope denied$"):
                replace(self.plan, **fields)

    def test_scope(self):
        for grant in (True, None, replace(self.grant, deadline=0),
                      replace(self.grant, plan_id="other")):
            with self.assertRaises(PermissionError):
                check(self.plan, grant)
        with self.assertRaises(PermissionError):
            _issue(self.plan, True)

    def test_persist_before_use(self):
        with self.book.reserve(STEPS[0]) as ticket:
            doc = self.reopen().snapshot()
            self.assertEqual((doc["status"], doc["remaining"]["visits"]), ("reserved", 840))
            ticket.claim("fit", ("central",))
            with self.assertRaises(PermissionError):
                ticket.claim("fit", ("central",))
        self.assertEqual(self.reopen().snapshot()["status"], "completed")
        with self.assertRaises(PermissionError), self.reopen().reserve(STEPS[0]):
            self.fail()

    def test_failure_consumes(self):
        with self.assertRaises(RuntimeError), self.book.reserve(STEPS[0]) as ticket:
            ticket.claim("fit", ("central",))
            raise RuntimeError
        self.assertEqual(self.reopen().snapshot()["remaining"]["central"], 2)
        for step in STEPS[:2]:
            with self.assertRaises(PermissionError), self.reopen().reserve(step):
                self.fail()

    def test_uncertain(self):
        with self.assertRaises(OSError), self.book.reserve(STEPS[0]) as ticket:
            ticket.claim("fit", ("central",))
            fault = patch.object(self.book, "_write", side_effect=OSError)
            fault.start()
            self.addCleanup(fault.stop)
        self.assertEqual(self.reopen().snapshot()["status"], "reserved")
        with self.assertRaises(PermissionError), self.reopen().reserve(STEPS[1]):
            self.fail()

    def test_exhaustion(self):
        for step in STEPS:
            with self.book.reserve(step) as ticket:
                ticket.claim(step.action, (step.arm,))
        self.assertFalse(any(self.reopen().snapshot()["remaining"].values()))
        with self.assertRaises(PermissionError), self.reopen().reserve(STEPS[0]):
            self.fail()

    def test_substitution_and_reset(self):
        with self.assertRaises(PermissionError), self.book.reserve(STEPS[1]):
            self.fail()
        with self.assertRaises(PermissionError):
            Ledger(self.root, self.plan, self.grant, create=True)
        self.book.path.write_bytes(b"{}")
        with self.assertRaises((KeyError, ValueError, PermissionError)):
            self.reopen()

    def test_spent_marker(self):
        marker = self.root / "test"
        _consume(marker)
        with self.assertRaises(FileExistsError):
            _consume(marker)
