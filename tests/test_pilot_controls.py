"""Isolated accounting only. No source or genuine receipt is provisioned."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from federated_learning.experiments import storage as st, plan, accounting as acct
from federated_learning.experiment_authorization import Plan, STEPS
from federated_learning.model_artifacts import _canonical
from federated_learning.model_registry import _root


def fixture(test):
    temp = TemporaryDirectory()
    test.addCleanup(temp.cleanup)
    access = object.__new__(st.Access)
    access.root = Path(temp.name)
    access.plan_id = "mock"
    access.start = st.monotonic()
    access.prepared = False
    access.check = lambda *args: None
    return access


def counts():
    return {s: (71, 72, 73) for s in plan.SCENARIOS}


class Controls(TestCase):
    def test_baseline(self):
        rev = "7a01652c0b079ec97219e3de78e23cdbc97a2fec"
        data = check_output(["git", "--no-replace-objects", "show",
                             rev + ":federated_learning/local_training.py"], cwd=plan.PROJECT)
        self.assertEqual(sha256(data).hexdigest(),
                         "efaedfa0c0a7f72b3b4236b8b21a63e93e09ae151ab383e75cf240502f233a61")
        from federated_learning.experiments.matrix import historical, PILOT
        self.assertEqual(sha256(historical()).hexdigest(), PILOT)
        with self.assertRaises(PermissionError):
            plan.verified_plan()  # current code is not the frozen pilot
        with patch.object(plan, "proposal", return_value=b"altered"), self.assertRaises(PermissionError):
            plan.verified_plan()

    def test_default_denial(self):
        with patch.object(st, "_acl") as probe:
            for bad in (None, True, Plan().fingerprint):
                with self.assertRaises(PermissionError):
                    st.authorize(bad)
            probe.assert_not_called()
        with self.assertRaises(PermissionError):
            st.Access(None, "mock", 1, 0, 0)
        for identity, now in (("different", 1), ("mock", 100)):
            with self.assertRaises(PermissionError):
                st._approval(_canonical(dict(stage="M11-03-C", operator="Monish", plan="mock",
                                             decision="approved", expires_utc=50)), identity, now)

    def test_permissions_and_reparse(self):
        access = fixture(self)
        with patch.object(st.os, "name", "nt"), patch.object(st.subprocess, "run") as ps:
            ps.return_value.returncode = 1
            with self.assertRaises(PermissionError):
                st._acl(access.root)
        with patch.object(Path, "lstat") as info:
            info.return_value.st_file_attributes = 1024
            with self.assertRaises(ValueError):
                _root(access.root)
        with self.assertRaises(PermissionError):
            access.save("../other", b"unsafe")

    def test_limits(self):
        values = [10, 1024, 100, 20, 1000, 2**31]
        st._limits(*values)
        for index, bad in enumerate((1800, 2**30, 2**20, 10000001, 3000000000, 2**30)):
            args = values.copy()
            args[index] = bad
            with self.assertRaises(PermissionError):
                st._limits(*args)

    def test_receipt_damage(self):
        access = fixture(self)
        del access.check
        access._seal = st._SEAL
        access.receipt = b"expected-mock"
        access.expiry = st.time() + 30
        (access.root / "consumed").write_bytes(b"broken")
        with patch.object(st, "HOME", access.root), self.assertRaises(PermissionError):
            access.check()

    def test_reservation_and_exclusion(self):
        access = fixture(self)
        book = acct.Journal(access, counts())
        with book.reserve(book.steps[0]) as ticket:
            self.assertIn(b"reserved", (access.root / "ledger").read_bytes())
            with self.assertRaises(PermissionError), book.reserve(book.steps[0]):
                self.fail()
            ticket.claim("fit", ("central",))
            with self.assertRaises(PermissionError):
                ticket.claim("fit", ("central",))
        with self.assertRaises(PermissionError):
            acct.Journal(access, counts())
        with self.assertRaises(PermissionError), book.reserve(STEPS[0]):
            self.fail()
        (access.root / "ledger").write_bytes(b"broken")
        with self.assertRaises(PermissionError):
            book.verify()

    def test_failed_and_interrupted(self):
        for interrupt in (True, False):
            access = fixture(self)
            book = acct.Journal(access, counts())
            with self.assertRaises((RuntimeError, OSError)), book.reserve(book.steps[0]):
                if interrupt:
                    book._persist = lambda: (_ for _ in ()).throw(OSError())
                raise RuntimeError
            raw = (access.root / "ledger").read_bytes()
            self.assertIn(b"reserved" if interrupt else b"failed", raw)
            with self.assertRaises(PermissionError), book.reserve(book.steps[1]):
                self.fail()

    def test_racing_reservations(self):
        book = acct.Journal(fixture(self), counts())

        def contender(_):
            try:
                with book.reserve(book.steps[0]) as ticket:
                    ticket.claim("fit", ("central",))
                return True
            except PermissionError:
                return False

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(contender, range(2))), 1)

    def test_complete_mock_schedule(self):
        book = acct.Journal(fixture(self), counts())
        for step in book.steps:
            with book.reserve(step) as token:
                token.claim(step.action, (step.arm,))
                if step.action == "publish":
                    for key in acct.NESTED:
                        token.charge(key)
                    with self.assertRaises(PermissionError):
                        token.charge("primary")
        self.assertEqual((book.index, book.nested), (60, 24))
        self.assertEqual(sum(s.visits for s in book.steps), 3240)
        with self.assertRaises(PermissionError), book.reserve(book.steps[0]):
            self.fail()
        with self.assertRaises(PermissionError):
            acct.schedule({s: (1, 1, 1) for s in plan.SCENARIOS})
