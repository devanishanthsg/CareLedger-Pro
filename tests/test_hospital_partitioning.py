"""Synthetic only. No external datasets or model state."""
import ast
from dataclasses import asdict
import inspect
import json
from unittest import TestCase

from federated_learning import partitioning as p


def synthetic(size=300):
    return tuple(p.Group(f"g{i}", 1 + i % 3, 1 + (i + 1) % 3) for i in range(size))


class SyntheticAllocationTests(TestCase):
    groups = synthetic()

    def test_scenarios_and_conservation(self):
        for scenario, weights in (("iid-proxy", (10, 10, 10)), ("quantity-skew", (15, 9, 6))):
            result = p.allocate(self.groups, scenario)
            self.assertCountEqual((k for k, _ in result.membership), (g.key for g in self.groups))
            rows = result.summaries
            self.assertEqual([r.site for r in rows], list(p.SITES))
            self.assertEqual([sum(getattr(r, name) for r in rows)
                              for name in ("groups", "negative", "positive", "observations")],
                             [300, 600, 600, 1200])
            for r, w in zip(rows, weights):
                self.assertLessEqual(abs(r.observations - 40*w), 24)
                self.assertLessEqual(abs(100*r.positive - 50*r.observations), 3*r.observations)

    def test_replay_across_feature_views(self):
        for scenario in ("iid-proxy", "quantity-skew"):
            minimal = p.allocate(self.groups, scenario)
            expanded = p.allocate(reversed(self.groups), scenario, seed=7101)
            self.assertEqual(minimal.private, expanded.private)
            self.assertEqual(minimal.fingerprint, expanded.fingerprint)
            self.assertEqual(minimal, p.authenticate(self.groups, scenario, expanded.private,
                                                     minimal.fingerprint))

    def test_tampering(self):
        a = p.allocate(self.groups, "iid-proxy")
        for data in (a.private + b" ", a.private.replace(b"7101", b"7102"),
                     a.private.replace(b"sim-a", b"sim-b"), b"{}"):
            with self.assertRaises(ValueError):
                p.authenticate(self.groups, a.scenario, data, a.fingerprint)
        with self.assertRaises(ValueError):
            p.authenticate(self.groups, a.scenario, a.private, "0"*64)

    def test_bad_membership(self):
        pairs = p.allocate(self.groups, "iid-proxy").membership
        key, site = pairs[0]
        other = next(s for s in p.SITES if s != site)
        for invalid in (pairs[1:], pairs + ((key, other),), pairs + pairs[:1],
                        (("extra", site),) + pairs[1:], ((key, "other"),) + pairs[1:]):
            with self.assertRaises(ValueError):
                p.verify(self.groups, "iid-proxy", invalid)

    def test_invalid_groups(self):
        for args in (("", 1, 1), ("g ", 2, 2), ("g"*65, 1, 1), ("G", 1, 2),
                     ("g", True, 0), ("g", 1, False), ("g", 1.0, 0), ("g", -1, 2),
                     ("g", 0, 0), ("g", 0, 2**63)):
            with self.assertRaises(ValueError):
                p.Group(*args)
        with self.assertRaises(TypeError):
            p.Group("g", 1)
        for groups in (self.groups * 2, [{"key": "g"}], [(1, 2, 3)]):
            with self.assertRaises(ValueError):
                p.allocate(groups, "iid-proxy")

    def test_configuration(self):
        for scenario, seed in (("other", 7101), ("iid-proxy", True), ("quantity-skew", 42),
                               ("iid-proxy", 7101.0)):
            with self.assertRaises(ValueError):
                p.allocate(self.groups, scenario, seed=seed)

    def test_infeasible(self):
        for groups in (synthetic(2), synthetic(2) + (p.Group("x", 1, 0),),
                       synthetic(2) + (p.Group("x", 0, 1),),
                       synthetic(3) + (p.Group("x", 100, 100),),
                       tuple(p.Group(f"x{i}", 0, 2) for i in range(5))):
            with self.assertRaises(p.Infeasible):
                p.allocate(groups, "iid-proxy")

    def test_greedy_exhaustion(self):
        with self.assertRaises(p.Unsatisfied):
            p.allocate([p.Group(f"x{i}", 3, 3) for i in range(4)], "iid-proxy")

    def test_empty_and_single_class(self):
        groups = [p.Group(f"x{i}", i % 2, 1 - i % 2) for i in range(6)]
        for indices in ((0, 1, 0, 1, 0, 1), (0, 1, 0, 1, 2, 2)):
            with self.assertRaises(p.Unsatisfied):
                p.verify(groups, "iid-proxy", [(g.key, p.SITES[i]) for g, i in zip(groups, indices)])
        self.assertEqual(len(p.allocate(groups, "iid-proxy").summaries), 3)

    def test_inclusive_limits(self):
        def check(extra, shift):
            sizes = (2400 - extra, 1500 + extra, 1100)
            positives = (1272 + shift, 708 - shift, 520)
            groups = [p.Group(s, n - k, k) for s, n, k in zip(p.SITES, sizes, positives)]
            return p.verify(groups, "quantity-skew", [(s, s) for s in p.SITES])

        first = check(0, 0).summaries[0]
        self.assertEqual((first.share_gap, first.prevalence_gap), (p.SHARE, p.RATE))
        with self.assertRaises(p.Unsatisfied):
            check(1, 0)
        with self.assertRaises(p.Unsatisfied):
            check(0, 1)

    def test_public_fields(self):
        a = p.allocate(self.groups, "iid-proxy")
        for row in a.summaries:
            self.assertEqual(set(asdict(row)), {"site", "groups", "observations", "negative",
                             "positive", "share", "prevalence", "share_gap", "prevalence_gap"})
        self.assertNotIn("g299", repr(a))
        self.assertEqual(json.loads(a.private)["version"], 1)

    def test_standalone(self):
        tree = ast.parse(inspect.getsource(p))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, {"dataclasses", "fractions", "hashlib"})
            if isinstance(node, ast.Import):
                self.assertLessEqual({name.name for name in node.names}, {"json", "re"})
            if isinstance(node, ast.Name):
                self.assertNotIn(node.id, {"open", "__import__"})
