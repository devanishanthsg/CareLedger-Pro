"""Synthetic only. The numerical matrix requires explicit one-run opt-in."""
import ctypes
from dataclasses import replace
from hashlib import sha256
import os
from threading import Event
from time import monotonic, process_time
from unittest import TestCase, skipUnless
from unittest.mock import patch

import numpy as np

from federated_learning import local_training as local, scoped_dataset as scoped
from federated_learning.global_state import initialize
from federated_learning.local_training_config import Policy
from federated_learning.training_identity import Operation, derive_seed, seed_input


FEATURES = ("diabetes-expanded-v2", "heart-minimal-v1", "heart-expanded-v2",
            "readmission-minimal-v1", "readmission-expanded-v2")
SCENARIOS = ("iid-proxy", "quantity-skew")
SITES = ("sim-a", "sim-b", "sim-c")
REPORT = {}


def parent_for(feature, scenario):
    policy = Policy.reference(feature)
    parent = initialize(policy)
    if scenario == "quantity-skew":
        w, b = parent.extract()
        w[:] = np.arange(1, w.size+1) / 512
        b[:] = -0.125
        parent = local.State(parent.spec, parent.config, w, b)
    return policy, parent, local.wire.dumps(parent)


def operation(policy, data, scenario, site):
    return Operation(session="synthetic-m08", policy=policy, site=site, scenario=scenario,
                     round_number=0, parent_version=0, parent_sha256=sha256(data).hexdigest())


def fixture(task):
    width = scoped.source.CONTEXTS[task][-1][1]
    y = np.tile(np.array([0, 1], dtype=np.uint8), 30)
    indices = np.repeat(np.arange(30), 2)
    # Pure numerical signal with paired negative and positive examples in every group.
    x = ((np.arange(60 * width).reshape(60, width) % 13 - 6) / 16).astype(np.float32)
    x[:, 0] = y.astype(np.float32) - 0.5
    groups = tuple(scoped.engine.Group(f"g{i}", 1, 1) for i in range(30))
    return x, y, indices, groups


def schedule():
    seeds = {}
    for feature in FEATURES:
        for scenario in SCENARIOS:
            policy, _, data = parent_for(feature, scenario)
            for site in SITES:
                op = operation(policy, data, scenario, site)
                for purpose in ("order", "estimator"):
                    raw = seed_input(op, purpose, 0)
                    seed = derive_seed(op, purpose, 0)
                    if seeds.setdefault(seed, raw) != raw:
                        raise ValueError("unexpected seed collision")
    if len(seeds) != 36:
        raise ValueError("unexpected pairing")
    return len(seeds)


class Preflight(TestCase):
    def test_schedule_and_scopes_without_fits(self):
        self.assertEqual(schedule(), 36)
        seen = []
        for task in scoped.source.CONTEXTS:
            buffers = fixture(task)
            for scenario, sizes in zip(SCENARIOS, ((20, 20, 20), (30, 18, 12))):
                members = scoped._membership(buffers[-1], scenario, None)
                def check(client, scope):
                    self.assertEqual(scope.count, sizes[SITES.index(scope.site)])
                    pol, _, data = parent_for(scope.feature, scenario)
                    op = operation(pol, data, scenario, scope.site)
                    local._scope(client, scope, op, scope.width)
                    seen.append(scope.count)
                scoped._visit(task, scenario, buffers, members, check, "synthetic")
        self.assertEqual((len(seen), sum(seen)), (30, 600))

    def setUp(self):
        pol, state, self.data = parent_for(FEATURES[0], SCENARIOS[0])
        self.op = operation(pol, self.data, SCENARIOS[0], SITES[0])
        self.client = local.HospitalClient(SITES[0])
        self.x, self.y = fixture(pol.task)[:2]
        self.scope = self.client._prepare(self.op.scenario, state.spec, 60, self.x,
                                           self.y, population="synthetic")
        self.addCleanup(self.client.close)

    def args(self):
        return dict(client=self.client, scope=self.scope, payload=self.data, operation=self.op,
                    trusted=self.op, budget=local.Budget(), synthetic=True)

    def test_no_fit_on_invalid_authority(self):
        cases = [dict(client=None), dict(synthetic=1), dict(synthetic=False),
                 dict(scope=replace(self.scope)), dict(payload=b"bad")]
        for change in (dict(site="sim-b"), dict(scenario=SCENARIOS[1]),
                       dict(policy=Policy.reference(FEATURES[1])), dict(parent_sha256="f"*64)):
            other = replace(self.op, **change)
            cases.extend([dict(operation=other), dict(operation=other, trusted=other)])
        foreign = local.HospitalClient("sim-a")
        scope = foreign._prepare(self.op.scenario, initialize(self.op.policy).spec, 60,
                                 self.x, self.y, population="verified-training")
        cases.append(dict(client=foreign, scope=scope))
        self.addCleanup(foreign.close)
        with patch.object(local.SGDClassifier, "fit") as fit:
            for change in cases:
                with self.assertRaises((ValueError, PermissionError)):
                    local.train_local(**(self.args() | change))
            self.client.close()
            with self.assertRaises(ValueError):
                local.train_local(**self.args())
            fit.assert_not_called()

    def test_bad_data_and_preflight_limits(self):
        with patch.object(local.SGDClassifier, "fit") as fit:
            for pair in ((self.x[:0], self.y[:0]), (self.x, self.y*0), (self.x, self.y*2),
                         (self.x*np.nan, self.y), (self.x[:, :-1], self.y)):
                with patch.object(local.HospitalClient, "dataset", return_value=pair):
                    with self.assertRaises(ValueError):
                        local.train_local(**self.args())
            with self.assertRaises(TimeoutError):
                local.train_local(**self.args(), deadline=0)
            event = Event()
            event.set()
            with self.assertRaises(InterruptedError):
                local.train_local(**self.args(), cancelled=event)
            for key, limit in (("attempts", 60), ("reserved", 1200)):
                args = self.args()
                setattr(args["budget"], key, limit)
                with self.assertRaises(RuntimeError):
                    local.train_local(**args)
            fit.assert_not_called()

    def test_injected_failures_no_real_estimator(self):
        for fault in ("error", "iteration", "shape", "finite", "classes", "cancel", "late"):
            args = self.args()
            event = Event()
            clock = [0.]
            with patch.object(local, "SGDClassifier") as constructor, \
                    patch.object(local, "monotonic", side_effect=lambda: clock[0]):
                model = constructor.return_value
                model.n_iter_ = 0 if fault == "iteration" else 1
                model.t_ = 61
                model.classes_ = [1, 0] if fault == "classes" else [0, 1]
                model.coef_ = np.zeros((1, 19 if fault == "shape" else 20))
                model.intercept_ = np.array([np.inf if fault == "finite" else 0.])
                def inject(*unused, **kwargs):
                    if fault == "error":
                        raise ArithmeticError
                    if fault == "cancel":
                        event.set()
                    if fault == "late":
                        clock[0] = 2.
                model.fit.side_effect = inject
                error = {"cancel": InterruptedError, "late": TimeoutError,
                         "error": RuntimeError}.get(fault, ValueError)
                with self.assertRaises(error):
                    local.train_local(**args, deadline=1., cancelled=event)
                self.assertEqual(args["budget"].attempts, 1)
                model.fit.assert_called_once()


def peak_bytes():
    if os.name != "nt":
        return None
    buf = (ctypes.c_size_t * 10)()
    if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), buf, ctypes.sizeof(buf)):
        return buf[8 // ctypes.sizeof(ctypes.c_size_t)]
    return None


@skipUnless(os.environ.get("M08_SYNTHETIC_MATRIX") == "authorized-60", "explicit fit budget required")
class NumericalMatrix(TestCase):
    def test_matrix_once(self):
        start, cpu = monotonic(), process_time()
        self.assertEqual(schedule(), 36)
        budget = local.Budget()
        original = local.SGDClassifier.fit
        records, previous = [], []
        calls = 0

        def visit(client, scope):
            nonlocal calls
            policy, parent, data = parent_for(scope.feature, scope.scenario)
            op = operation(policy, data, scope.scenario, scope.site)
            x, y = client.dataset(scope)
            before = x.tobytes(), y.tobytes()
            order = np.random.Generator(np.random.PCG64(derive_seed(op, "order", 0))).permutation(len(y))
            w, b = parent.extract()
            def observe(estimator, features, labels, *, coef_init, intercept_init):
                nonlocal calls
                self.assertLess(calls, 60)
                self.assertEqual(estimator.get_params()["random_state"], derive_seed(op, "estimator", 0))
                for key, value in parent.config.settings().items():
                    if key != "random_state":
                        self.assertEqual(estimator.get_params()[key], value)
                np.testing.assert_array_equal(features, x[order])
                np.testing.assert_array_equal(labels, y[order])
                np.testing.assert_array_equal(coef_init, w)
                np.testing.assert_array_equal(intercept_init, b)
                self.assertFalse(np.shares_memory(coef_init, w) or np.shares_memory(intercept_init, b))
                self.assertLess(peak_bytes() or 0, 512*1024**2)
                calls += 1
                return original(estimator, features, labels, coef_init=coef_init,
                                intercept_init=intercept_init)

            repeats = []
            elapsed = []
            with patch.object(local.SGDClassifier, "fit", observe):
                for _ in range(2):
                    result = local.train_local(client, scope, data, replace(op), trusted=op,
                                               synthetic=True, budget=budget, deadline=start+900)
                    self.assertEqual(result.operation, op)
                    self.assertEqual(result.operation.policy_id, policy.fingerprint)
                    self.assertEqual((result.epochs, result.visits, result.observations),
                                     (1, scope.count, scope.count))
                    self.assertEqual((x.tobytes(), y.tobytes()), before)
                    self.assertEqual(local.wire.dumps(parent), data)
                    self.assertEqual(local.wire.fingerprint(parent), op.parent_sha256)
                    updated = local.wire.dumps(result.state)
                    self.assertNotEqual(updated, data)
                    self.assertEqual(sha256(updated).hexdigest(), result.update_sha256)
                    repeats.append((updated, result.update_sha256,
                                    tuple(a.tobytes() for a in result.state.extract())))
                    elapsed.append(result.elapsed_seconds)
                    for state, fingerprint in previous:
                        self.assertEqual(local.wire.fingerprint(state), fingerprint)
                    previous.append((result.state, result.update_sha256))
                with self.assertRaisesRegex(RuntimeError, "budget exhausted"):
                    local.train_local(client, scope, data, op, trusted=op, synthetic=True, budget=budget)
            self.assertEqual(repeats[0], repeats[1])
            self.assertEqual(set(client.metadata()), {"site", "state", "scenario", "task",
                                                      "feature", "revision"})
            records.append(dict(feature=scope.feature, scenario=scope.scenario, site=scope.site,
                                observations=scope.count, parent=op.parent_sha256,
                                policy=op.policy_id, update=repeats[0][1], elapsed=elapsed))

        try:
            for task in scoped.source.CONTEXTS:
                buffers = fixture(task)
                for scenario in SCENARIOS:
                    members = scoped._membership(buffers[-1], scenario, None)
                    scoped._visit(task, scenario, buffers, members, visit, "synthetic")
            self.assertEqual(len({(r["feature"], r["scenario"], r["site"]) for r in records}), 30)
            self.assertEqual((calls, budget.attempts, budget.completed, budget.reserved, budget.visits),
                             (60, 60, 60, 1200, 1200))
            self.assertLess(peak_bytes() or 0, 512*1024**2)
            self.assertLess(monotonic()-start, 900)
        finally:
            REPORT.update(attempted=calls, completed=budget.completed, visits=budget.visits,
                          wall_seconds=monotonic()-start, cpu_seconds=process_time()-cpu,
                          peak_process_bytes=peak_bytes(), combinations=records)
