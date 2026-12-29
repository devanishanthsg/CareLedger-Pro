"""Check the local result contract without preparing clients or fitting."""
from dataclasses import fields
from unittest import TestCase

import numpy as np

from federated_learning.global_state import initialize, restore
from federated_learning.local_training import Result
from federated_learning.local_training_config import Policy
from federated_learning.training_identity import Operation
from machine_learning.models import serialization as wire
from machine_learning.models.state import State, identity


class ResultContract(TestCase):
    def test_full_state_and_metadata(self):
        self.assertEqual([f.name for f in fields(Result)],
                         ["operation", "state", "update_sha256", "observations", "elapsed_seconds"])
        for feature, width in (("diabetes-expanded-v2", 20), ("heart-minimal-v1", 6),
                               ("heart-expanded-v2", 18), ("readmission-minimal-v1", 13),
                               ("readmission-expanded-v2", 25)):
            with self.subTest(feature=feature):
                policy = Policy.reference(feature)
                zero = initialize(policy)
                parent = State(zero.spec, zero.config, np.ones((1, width)), np.ones(1))
                payload = wire.dumps(parent)
                op = Operation(session="fixture", policy=policy, scenario="iid-proxy",
                               site="sim-a", round_number=2, parent_version=1,
                               parent_sha256=wire.fingerprint(parent))
                local = restore(payload, op, trusted=op)
                w, b = local.extract()
                w[0, -1] += 2
                b[0] += 3
                state = State(local.spec, local.config, w, b)
                result = Result(op, state, wire.fingerprint(state), 7, 0.0)
                decoded = wire.loads(wire.dumps(result.state), parent.spec)
                coef, intercept = decoded.extract()
                self.assertEqual((coef.shape, intercept.shape), ((1, width), (1,)))
                self.assertEqual((coef.dtype, intercept.dtype), (np.float64, np.float64))
                np.testing.assert_array_equal(coef, w)
                np.testing.assert_array_equal(intercept, b)
                self.assertEqual(identity(decoded.spec)["classes"], [0, 1])
                self.assertEqual(result.update_sha256, wire.fingerprint(decoded))
                self.assertEqual(result.operation.policy_id, policy.fingerprint)
                self.assertEqual((result.epochs, result.observations, result.visits), (1, 7, 7))
                self.assertEqual(payload, wire.dumps(parent))
