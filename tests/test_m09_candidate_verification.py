"""Ordinary synthetic integrity checks. No experiment matrix or training."""
from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
from unittest import TestCase

from federated_learning import admission as a
from federated_learning.aggregation import aggregate
from federated_learning.candidate_verification import VerificationError, verify_candidate
from federated_learning.local_training_config import Policy
from machine_learning.models import serialization as wire
from machine_learning.models.state import State

if __package__:
    from .test_federated_aggregation import fixture
else:
    from test_federated_aggregation import fixture


class CandidateTests(TestCase):
    def setUp(self):
        self.ctx, self.rows = fixture()
        self.snapshot = a.admit(self.ctx, self.rows)
        self.good = aggregate(self.ctx, self.rows)

    def reject(self, candidate, **kwargs):
        with self.assertRaisesRegex(VerificationError, "^candidate or round evidence rejected$"):
            verify_candidate(candidate, self.ctx, self.rows, **kwargs)

    def test_repeated_immutable(self):
        original = deepcopy((self.ctx, self.rows, self.good))
        for snapshot in (None, self.snapshot):
            self.assertIs(verify_candidate(self.good, self.ctx, self.rows[::-1],
                                           snapshot=snapshot), True)
        self.assertEqual(original, (self.ctx, self.rows, self.good))
        self.assertEqual(self.good.parent_sha256, self.ctx.expected[0].operation.parent_sha256)
        with self.assertRaises(FrozenInstanceError):
            self.good.total = 0
        self.good.state().extract()[0].fill(77)
        self.assertEqual(self.good.payload, original[-1].payload)

    def test_envelope(self):
        for name, value in (
            ("session", "foreign"), ("scenario", "quantity-skew"), ("round_number", 5),
            ("parent_version", 8), ("parent_sha256", "a"*64), ("total", 9), ("total", 8.0),
            ("sites", self.good.sites[::-1]), ("sites", self.good.sites[:2]),
            ("weights", self.good.weights[::-1]), ("weights", list(self.good.weights)),
            ("aggregation_policy", "other"), ("verified", False), ("verified", 1),
            ("fingerprint", "b"*64), ("policy", Policy.reference("heart-expanded-v2")),
            ("policy", Policy.reference("readmission-minimal-v1")),
        ):
            with self.subTest(field=name):
                altered = deepcopy(self.good)
                object.__setattr__(altered, name, value)
                self.reject(altered)
        for field, value in (("experiment_seed", 43), ("local_epochs", True)):
            altered = deepcopy(self.good)
            object.__setattr__(altered.policy, field, value)
            self.reject(altered)
        self.reject(None)

    def test_rehashed_substitutions(self):
        state = self.good.state()
        for index in (0, 1):
            parts = state.extract()
            parts[index].flat[0] += 1
            other = State(state.spec, state.config, *parts)
            modified = replace(self.good, payload=wire.dumps(other))
            self.reject(modified)
            self.reject(replace(modified, fingerprint=wire.fingerprint(other)))

    def test_invalid_payload(self):
        data = self.good.payload
        for bad in (b"restricted-test-marker", data + b" ", data[:-1], b"x"*(wire.LIMIT+1),
                    bytearray(data)):
            self.reject(replace(self.good, payload=bad, fingerprint=sha256(bad).hexdigest()))
        import json
        for key, value in (("coef", "7ff8000000000000"), ("intercept", "7ff0000000000000")):
            doc = json.loads(data)
            doc[key] = [[value]] if key == "coef" else [value]
            bad = json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()
            self.reject(replace(self.good, payload=bad, fingerprint=sha256(bad).hexdigest()))

    def test_snapshot_and_changed_evidence(self):
        for total in (9, 8.0):
            self.reject(self.good, snapshot=replace(self.snapshot, total=total))
        self.rows[0] = replace(self.rows[0], result=replace(
            self.rows[0].result, state=self.rows[1].result.state,
            update_sha256=self.rows[1].result.update_sha256))
        self.reject(self.good, snapshot=self.snapshot)
        self.reject(self.good)

    def test_partial_and_quorum(self):
        partial = replace(self.ctx, partial=True)
        pair = self.rows[::2]
        out = aggregate(partial, pair)
        self.assertTrue(verify_candidate(out, partial, pair))
        for ctx, rows in ((self.ctx, pair), (partial, pair[:1]),
                          (partial, pair + [replace(self.rows[1], status="failed")])):
            with self.assertRaises(VerificationError):
                verify_candidate(out, ctx, rows)

    def test_trust_mismatch(self):
        self.ctx = replace(self.ctx, expected=tuple(
            replace(e, operation=replace(e.operation, parent_version=9))
            for e in self.ctx.expected))
        self.reject(self.good)
