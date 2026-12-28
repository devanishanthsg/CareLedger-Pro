"""Synthetic policy and ordering checks. No training operations."""
from dataclasses import FrozenInstanceError, replace
import os
import subprocess
import sys
from unittest import TestCase

from federated_learning.local_training_config import Policy, carrier
from federated_learning.training_identity import Operation, derive_seed, seed_input
from machine_learning.models.config import Config, HeartConfig, ReadmissionConfig


class PolicyTests(TestCase):
    def test_reference_and_historical_bounds(self):
        cases = [
            ("diabetes-expanded-v2", 20, 0.01, 0.0001, 10),
            ("heart-minimal-v1", 6, 0.01, 0.001, 50),
            ("heart-expanded-v2", 18, 0.01, 0.001, 50),
            ("readmission-minimal-v1", 13, 0.001, 0.001, 10),
            ("readmission-expanded-v2", 25, 0.001, 0.0001, 10),
        ]
        for name, width, eta, alpha, epochs in cases:
            policy = Policy.reference(name)
            spec, cfg = carrier(policy)
            self.assertEqual((spec.dimension, policy.eta0, policy.alpha, cfg.epochs),
                             (width, eta, alpha, epochs))
            self.assertEqual(policy.local_epochs, 1)
            self.assertEqual(policy.fingerprint, Policy.reference(name).fingerprint)
            with self.assertRaises(FrozenInstanceError):
                policy.local_epochs = 2
        for cls, allowed in [(Config, set(range(1, 11))), (HeartConfig, {10, 50}),
                             (ReadmissionConfig, {10})]:
            for epoch in (0, 1, 2, 10, 11, 50, 51):
                if epoch in allowed:
                    self.assertEqual(cls(epochs=epoch).epochs, epoch)
                else:
                    with self.assertRaises(ValueError):
                        cls(epochs=epoch)

    def test_invalid_policy(self):
        policy = Policy.reference("heart-minimal-v1")
        for key, values in dict(task=["unknown", "diabetes"], feature=["diabetes-minimal-v1", None],
                                revision=["2", 1], feature_sha256=["0"*64], version=[2, True],
                                local_epochs=[0, 2, True], experiment_seed=[True, 42.0, -1, 2**32, 123],
                                weighting=["balanced"], lifecycle=["carry"]).items():
            for value in values:
                with self.assertRaises(ValueError):
                    replace(policy, **{key: value})
        for key in ("alpha", "eta0"):
            for value in (False, 0, -1., 0.5, float("nan"), float("inf")):
                with self.assertRaises(ValueError):
                    replace(policy, **{key: value})
        with self.assertRaises(TypeError):
            replace(policy, unknown=True)

    def test_derivation_and_bounds(self):
        op = Operation(session="synthetic", policy=Policy.reference("heart-minimal-v1"),
                       scenario="iid-proxy", site="sim-a", round_number=0,
                       parent_version=0, parent_sha256="a"*64)
        vectors = [["diabetes","iid-proxy","sim-a",0,0,2063060434,2540250897],["heart","quantity-skew","sim-b",7,0,1682691535,1584576286],["readmission","iid-proxy","sim-c",12,0,3015185040,2076233182]]
        for task, scenario, site, number, epoch, order, estimator in vectors:
            for variant in (["expanded-v2"] if task == "diabetes" else ["minimal-v1", "expanded-v2"]):
                current = replace(op, policy=Policy.reference(task+"-"+variant),
                                  scenario=scenario, site=site, round_number=number)
                self.assertEqual(derive_seed(current, "order", epoch), order)
                self.assertEqual(derive_seed(current, "estimator", epoch), estimator)
        inputs = {seed_input(replace(op, site=s, round_number=r), p, i)
                  for s in ("sim-a", "sim-b", "sim-c") for r in range(2)
                  for p in ("order", "estimator") for i in range(2)}
        self.assertEqual(len(inputs), 24)
        for key, value in (("session", ""), ("session", "a"*65), ("site", "sim-x"),
                           ("scenario", "foreign"), ("policy", None), ("round_number", True),
                           ("round_number", -1), ("parent_version", 2**32),
                           ("parent_sha256", "f"*63), ("parent_sha256", "A"*64)):
            with self.assertRaises(ValueError):
                replace(op, **{key: value})
        for purpose, epoch in (("bad", 0), ("order", True), ("order", -1), ("order", 2**32)):
            with self.assertRaises(ValueError):
                derive_seed(op, purpose, epoch)

    def test_process_hash_independence(self):
        script = """
from federated_learning.training_identity import Operation, Policy, derive_seed
op = Operation(session='fixture', policy=Policy.reference('heart-expanded-v2'),
               scenario='quantity-skew', site='sim-b', round_number=7,
               parent_version=3, parent_sha256='a'*64)
print(derive_seed(op, 'order', 0))
"""
        for seed in ("7", "111"):
            self.assertEqual(subprocess.check_output([sys.executable, "-B", "-c", script],
                             env=dict(os.environ, PYTHONHASHSEED=seed)).strip(), b"1682691535")
