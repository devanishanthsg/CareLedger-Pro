"""Non-fitting full-state tests with a separate Fraction oracle."""
from dataclasses import FrozenInstanceError, replace
from fractions import Fraction
from itertools import permutations
from math import copysign, fsum, ulp
from sys import float_info
from unittest import TestCase

import numpy as np

from federated_learning import admission as a
from federated_learning.aggregation import aggregate, _coordinate
from federated_learning.global_state import initialize
from federated_learning.local_training import Result
from federated_learning.local_training_config import Policy
from federated_learning.training_identity import Operation
from machine_learning.models import serialization as wire
from machine_learning.models.state import State


def fixture(counts=(1, 2, 5), values=(-3.5, 0.25, 7.125), biases=(4., -2., 1.),
            feature="heart-minimal-v1"):
    policy = Policy.reference(feature)
    parent = initialize(policy)
    expected = tuple(a.Expected(Operation(
        session="math", site=site, scenario="iid-proxy", policy=policy, round_number=4,
        parent_version=2, parent_sha256=wire.fingerprint(parent)), n)
        for site, n in zip(a.SITES, counts, strict=True))
    rows = []
    for i, (item, v, b) in enumerate(zip(expected, values, biases, strict=True)):
        w = np.full((1, parent.spec.dimension), v, dtype=np.float64)
        w[0, 1::2] = -v
        state = State(parent.spec, parent.config, w, np.array([b], dtype=np.float64))
        result = Result(replace(item.operation), state, wire.fingerprint(state),
                        item.observations, 10.0 - i)
        rows.append(a.Contribution(result, "completed", "full", 1, item.observations))
    return a.Context(expected), rows


class NumericalTests(TestCase):
    def check_reference(self, candidate, rows):
        states = [row.result.state.extract() for row in rows]
        counts = [row.result.observations for row in rows]
        for k, array in enumerate(candidate.state().extract()):
            self.assertEqual(array.dtype, np.float64)
            self.assertTrue(np.isfinite(array).all())
            for index in np.ndindex(array.shape):
                values = [Fraction.from_float(float(pair[k][index])) for pair in states]
                reference = sum(n * x for n, x in zip(counts, values, strict=True)) / sum(counts)
                observed = Fraction.from_float(float(array[index]))
                scale = max(map(abs, values))
                self.assertLessEqual(min(values), observed)
                self.assertLessEqual(observed, max(values))
                if scale == 0 or reference == 0:
                    self.assertEqual(observed, 0)
                elif abs(reference) < Fraction.from_float(float_info.min):
                    # Round exact units of the subnormal lattice to the nearest even
                    # integer. This also handles a carry into the smallest normal.
                    unit = Fraction(1, 2**1074)
                    nearest = round(reference / unit) * unit
                    self.assertEqual(observed, nearest)
                    self.assertLessEqual(abs(observed - reference), unit / 2)
                else:
                    self.assertLessEqual(abs(observed - reference),
                                         scale / 10**14 + abs(reference) / 10**12)
                self.assertEqual(float(observed), float(reference))
                if observed == 0:
                    self.assertFalse(np.signbit(array[index]))

    def test_equal_counts_and_independent_bias(self):
        ctx, rows = fixture((3, 3, 3), (-6., 0., 3.), (1., 5., 6.))
        candidate = aggregate(ctx, rows)
        w, b = candidate.state().extract()
        self.assertEqual((w[0, 0], w[0, 1], b[0]), (-1., 1., 4.))
        self.assertEqual(candidate.weights, (1/3,)*3)
        self.check_reference(candidate, rows)

    def test_profiles_and_count_weights(self):
        for feature, d in (("diabetes-expanded-v2", 20), ("heart-minimal-v1", 6),
                           ("heart-expanded-v2", 18), ("readmission-minimal-v1", 13),
                           ("readmission-expanded-v2", 25)):
            with self.subTest(feature=feature):
                ctx, rows = fixture(feature=feature)
                out = aggregate(ctx, rows)
                self.assertEqual(out.policy, Policy.reference(feature))
                self.assertEqual((out.total, out.weights), (8, (1/8, 2/8, 5/8)))
                self.assertEqual(tuple(x.shape for x in out.state().extract()), ((1, d), (1,)))
                self.assertEqual(out.fingerprint, wire.fingerprint(out.state()))
                self.assertTrue(out.verified)
                self.check_reference(out, rows)

    def test_partial_and_quorum(self):
        ctx, rows = fixture()
        partial = replace(ctx, partial=True)
        pair = rows[::2]
        out = aggregate(partial, pair)
        self.assertEqual((out.sites, out.total, out.weights), (("sim-a", "sim-c"), 6, (1/6, 5/6)))
        self.check_reference(out, pair)
        for policy, items in ((ctx, pair), (partial, pair[:1]), (partial, [])):
            with self.assertRaises(a.AdmissionError):
                aggregate(policy, items)

    def test_isolated_singleton(self):
        self.assertEqual(_coordinate((-2.25,), (7,), 7, (1.,)), -2.25)

    def test_zero_and_identical(self):
        for x in (-0.0, -3.125, float_info.max):
            ctx, rows = fixture(values=(x,)*3, biases=(x,)*3)
            out = aggregate(ctx, rows)
            self.assertEqual(out.payload, wire.dumps(rows[0].result.state))
            self.check_reference(out, rows)
            if not x:
                for array in out.state().extract():
                    self.assertFalse(np.signbit(array).any())
                self.assertEqual(copysign(1., _coordinate((-0., 0.), (1, 1), 2, (.5, .5))), 1.)

    def test_permutations_and_snapshot(self):
        ctx, rows = fixture()
        snapshot = a.admit(ctx, rows)
        first = aggregate(ctx, rows)
        for order in permutations(rows):
            out = aggregate(ctx, order, snapshot=snapshot)
            self.assertEqual(out.sites, a.SITES)
            self.assertEqual(out, first)
            self.assertEqual(out.payload, first.payload)
            self.assertEqual(out.fingerprint, first.fingerprint)

    def test_max_total_and_small_influence(self):
        cap = a.MAX_TOTAL
        ctx, rows = fixture((cap-2, 1, 1), (0., 1., 0.))
        out = aggregate(ctx, rows)
        self.assertEqual(out.total, cap)
        self.assertEqual(out.state().extract()[0][0, 0], 1/cap)
        self.assertLessEqual(abs(fsum(out.weights)-1), 1e-15)
        self.check_reference(out, rows)
        with self.assertRaises(a.AdmissionError):
            aggregate(*fixture((cap-1, 1, 1)))

    def test_overflow_resistant_mean(self):
        m = float_info.max
        ctx, rows = fixture((20, 30, 40), (m, m/2, m), (-m, -m, -m/2))
        self.check_reference(aggregate(ctx, rows), rows)

    def test_extreme_cancellation(self):
        m = float_info.max
        ctx, rows = fixture((1, 1, 1), (m, 3., -m), (m, -m, 0.))
        out = aggregate(ctx, rows)
        w, b = out.state().extract()
        self.assertEqual((w[0, 0], b[0]), (1., 0.))
        self.check_reference(out, rows)

    def test_subnormal_rounding(self):
        u = ulp(0.)
        ctx, rows = fixture((1, 1, 2), (u, 3*u, u), (-u, -u, 0.))
        out = aggregate(ctx, rows)
        w, b = out.state().extract()
        self.assertEqual(w[0, 0], 2*u)
        self.assertEqual(b[0], 0.)
        self.assertFalse(np.signbit(b[0]))
        self.check_reference(out, rows)

    def test_binary64_lattice_midpoints(self):
        u = float.fromhex("0x0.0000000000001p-1022")
        normal = float.fromhex("0x1p-1022")
        last = float.fromhex("0x0.fffffffffffffp-1022")
        # Two equal halves. Expected values are analytical, independent of the oracle.
        for left, right, expected in (
            (0., u, 0.), (u, 2*u, 2*u), (2*u, 3*u, 2*u),
            (u, u, u), (-u, u, 0.), (last, last, last),
            (last, normal, normal), (normal, normal, normal),
            (normal, normal + u, normal),
        ):
            with self.subTest(left=left, right=right):
                ctx, rows = fixture((1, 1, 2), (left, left, right), (-left, -left, -right))
                out = aggregate(ctx, rows)
                w, b = out.state().extract()
                self.assertEqual((w[0, 0], w[0, 1], b[0]), (expected, -expected, -expected))
                self.check_reference(out, rows)
                if left == right:
                    self.assertEqual(out.payload, wire.dumps(rows[0].result.state))

    def test_parent_and_immutable_candidate(self):
        ctx, rows = fixture()
        original = tuple(wire.dumps(row.result.state) for row in rows)
        out = aggregate(ctx, rows)
        self.assertEqual(original, tuple(wire.dumps(row.result.state) for row in rows))
        self.assertEqual(out.parent_sha256, wire.fingerprint(initialize(out.policy)))
        self.assertEqual((out.session, out.round_number, out.parent_version), ("math", 4, 2))
        with self.assertRaises(FrozenInstanceError):
            out.total = 0
        out.state().extract()[0].fill(0.)
        rows.clear()
        self.assertEqual(wire.dumps(out.state()), out.payload)

    def test_forged_and_stale_admission(self):
        ctx, rows = fixture()
        snapshot = a.admit(ctx, rows)
        for forged in (replace(snapshot, total=7), replace(snapshot, entries=snapshot.entries[:2])):
            with self.assertRaises(a.AdmissionError):
                aggregate(ctx, rows, snapshot=forged)
        rows[0] = replace(rows[0], result=replace(rows[0].result, observations=5))
        with self.assertRaises(a.AdmissionError):
            aggregate(ctx, rows, snapshot=snapshot)

    def test_invalid_third_aborts(self):
        ctx, rows = fixture()
        for change in (dict(status="failed"), dict(representation="delta"),
                       dict(epochs=2), dict(visits=10)):
            with self.assertRaises(a.AdmissionError):
                aggregate(replace(ctx, partial=True), rows[:2] + [replace(rows[2], **change)])
        with self.assertRaises(a.AdmissionError):
            aggregate(ctx, rows[:2] + rows[:1])
