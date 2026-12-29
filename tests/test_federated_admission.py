"""Synthetic M09 admission fixtures only. No training or aggregation."""
from dataclasses import FrozenInstanceError, replace
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from federated_learning import admission as a
from federated_learning.global_state import initialize
from federated_learning.local_training import Result
from federated_learning.local_training_config import Policy
from federated_learning.training_identity import Operation
from machine_learning.models import serialization as wire
from machine_learning.models.state import State


def fixture(feature="heart-minimal-v1", counts=(7, 11, 13)):
    policy = Policy.reference(feature)
    parent = initialize(policy)
    expected = tuple(a.Expected(Operation(
        session="fixture", policy=policy, scenario="iid-proxy", site=site,
        round_number=3, parent_version=2, parent_sha256=wire.fingerprint(parent)), n)
        for site, n in zip(a.SITES, counts, strict=True))
    rows = []
    for item in expected:
        op = replace(item.operation, policy=Policy.reference(feature))
        w, b = parent.extract()
        w[0, -1], b[0] = 2, -1
        state = State(parent.spec, parent.config, w, b)
        result = Result(op, state, wire.fingerprint(state), item.observations, 0.0)
        rows.append(a.Contribution(result, "completed", "full", 1, item.observations))
    return a.Context(expected), rows


class AdmissionTests(TestCase):
    def setUp(self):
        self.ctx, self.rows = fixture()
        self.first = self.rows[0]
        self.result = self.first.result
        self.op = self.result.operation

    def reject(self, **changes):
        first = replace(self.first, result=replace(self.result, **changes))
        with self.assertRaises(a.AdmissionError):
            a.admit(self.ctx, [first, *self.rows[1:]])

    def test_three_identical_states_in_site_order(self):
        out = a.admit(self.ctx, self.rows[::-1])
        self.assertEqual(out.sites, a.SITES)
        self.assertEqual(out.total, 31)
        self.assertEqual(len({e.update_sha256 for e in out.entries}), 1)
        self.assertEqual(out.status, "accepted")
        self.assertEqual(out, a.admit(self.ctx, self.rows))

    def test_profiles(self):
        for feature, d in (("diabetes-expanded-v2", 20), ("heart-minimal-v1", 6),
                           ("heart-expanded-v2", 18), ("readmission-minimal-v1", 13),
                           ("readmission-expanded-v2", 25)):
            with self.subTest(feature=feature):
                ctx, rows = fixture(feature)
                for entry in a.admit(ctx, rows).entries:
                    w, b = entry.state().extract()
                    self.assertEqual((w.shape, b.shape), ((1, d), (1,)))
                    self.assertEqual((w.dtype, b.dtype), (np.float64, np.float64))
                    self.assertEqual(wire.fingerprint(entry.state()), entry.update_sha256)
        with self.assertRaises(ValueError):
            Policy.reference("diabetes-minimal-v1")

    def test_partial(self):
        ctx = replace(self.ctx, partial=True)
        pair = self.rows[::2]
        out = a.admit(ctx, pair)
        self.assertEqual((out.sites, out.total), (("sim-a", "sim-c"), 20))
        for policy, rows in ((self.ctx, pair), (ctx, []), (ctx, pair[:1]),
                             (replace(ctx, quorum=3), pair)):
            with self.assertRaises(a.AdmissionError):
                a.admit(policy, rows)

    def test_context_validation(self):
        x, y, z = self.ctx.expected
        for change in (dict(expected=(x, x)), dict(expected=(x,)), dict(quorum=True),
                       dict(quorum=1), dict(partial=1), dict(expected=[x, y, z]),
                       dict(expected=(x, replace(y, observations=True), z)),
                       dict(expected=(x, replace(y, operation=replace(y.operation, round_number=4)), z))):
            with self.assertRaises(a.AdmissionError):
                a.admit(replace(self.ctx, **change), self.rows)

    def test_duplicate_and_unexpected(self):
        with self.assertRaisesRegex(a.AdmissionError, "duplicate"):
            a.admit(self.ctx, [self.first, self.first, self.rows[2]])
        with self.assertRaisesRegex(a.AdmissionError, "duplicate"):
            a.admit(self.ctx, [self.first, replace(self.first, result=replace(
                self.result, operation=replace(self.op, session="other")))])
        with self.assertRaisesRegex(a.AdmissionError, "unexpected"):
            a.admit(a.Context(self.ctx.expected[:2]), self.rows)
        object.__setattr__(self.op, "site", "unknown")
        self.reject()

    def test_operation_mismatch(self):
        for change in (dict(session="other"), dict(round_number=1), dict(parent_version=1),
                       dict(parent_sha256="a"*64), dict(scenario="quantity-skew"),
                       dict(policy=Policy.reference("diabetes-expanded-v2")),
                       dict(policy=Policy.reference("heart-expanded-v2"))):
            self.reject(operation=replace(self.op, **change))
        object.__setattr__(self.op.policy, "local_epochs", True)
        self.reject()

    def test_common_wrong_parent(self):
        rows = [replace(x, result=replace(x.result, operation=replace(
            x.result.operation, parent_sha256="b"*64))) for x in self.rows]
        with self.assertRaises(a.AdmissionError):
            a.admit(self.ctx, rows)

    def test_incompatible_state_or_carrier(self):
        other = initialize(Policy.reference("heart-expanded-v2"))
        model = self.result.state
        wrong = State(model.spec, replace(model.config, epochs=10), *model.extract())
        for state in (other, wrong):
            self.reject(state=state, update_sha256=wire.fingerprint(state))

    def test_invalid_parameter_arrays(self):
        w, b = self.result.state.extract()
        for pair in ((w.T, b), (w, b.reshape(1, 1)), (w.astype(np.float32), b),
                     (w, b.astype(np.float32)), (w * np.nan, b), (w, b * np.inf)):
            with patch.object(State, "extract", return_value=pair):
                self.reject()

    def test_invalid_wire_and_fingerprint(self):
        self.reject(update_sha256="f"*64)
        payload = wire.dumps(self.result.state)
        for bad in (payload + b" ", b"x"*(wire.LIMIT+1),
                    payload.replace(b'"revision":1', b'"revision":2'),
                    payload.replace(b'"classes":[0,1]', b'"classes":[1,0]')):
            self.assertNotEqual(bad, payload)
            with patch.object(wire, "dumps", return_value=bad):
                self.reject()

    def test_sample_count_types_and_mismatch(self):
        for value in (0, -1, True, False, 7.0, 1.5, float("nan"), float("inf"), "7",
                      None, np.int64(7), 8):
            self.reject(observations=value)

    def test_total_limit(self):
        cap = a.MAX_TOTAL
        self.assertEqual(a.admit(*fixture(counts=(cap-2, 1, 1))).total, cap)
        with self.assertRaisesRegex(a.AdmissionError, "ceiling"):
            a.admit(*fixture(counts=(cap-1, 1, 1)))

    def test_invalid_submission_aborts_even_with_quorum(self):
        for change in (dict(epochs=True), dict(epochs=2), dict(visits=8),
                       dict(status="failed"), dict(status="pending"), dict(result=None),
                       dict(representation="delta")):
            with self.assertRaises(a.AdmissionError):
                a.admit(replace(self.ctx, partial=True),
                        [*self.rows[1:], replace(self.first, **change)])

    def test_detached_immutable_snapshot(self):
        before = wire.dumps(self.result.state)
        out = a.admit(self.ctx, self.rows)
        entry = out.entries[0]
        self.assertEqual(wire.dumps(self.result.state), before)
        self.assertEqual(entry.payload, before)
        with self.assertRaises(FrozenInstanceError):
            entry.observations = 9
        entry.state().extract()[0].fill(99)
        object.__setattr__(self.result.state, "_bias", b"")
        object.__setattr__(self.op, "session", "changed")
        self.rows.clear()
        self.assertEqual(wire.dumps(entry.state()), before)
        self.assertEqual(entry.operation.session, "fixture")

    def test_revalidation(self):
        out = a.admit(self.ctx, self.rows)
        self.assertIsNot(a.revalidate(self.ctx, self.rows, out), out)
        for forged in (replace(out, total=10), replace(out, entries=out.entries[::-1])):
            with self.assertRaises(a.AdmissionError):
                a.revalidate(self.ctx, self.rows, forged)
