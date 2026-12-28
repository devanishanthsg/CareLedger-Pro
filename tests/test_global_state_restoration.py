"""In-memory synthetic model bytes only."""
from dataclasses import replace
from hashlib import sha256
import json
from unittest import TestCase

import numpy as np

from federated_learning.global_state import initialize, restore
from federated_learning.local_training_config import Policy
from federated_learning.training_identity import Operation
from machine_learning.models import serialization as wire
from machine_learning.models.state import State


def expected(policy, data):
    return Operation(session="fixture", policy=policy, site="sim-a", scenario="iid-proxy",
                     round_number=1, parent_version=1, parent_sha256=sha256(data).hexdigest())


class RestorationTests(TestCase):
    def test_all_contexts_and_independent_ownership(self):
        for feature in ("diabetes-expanded-v2", "heart-minimal-v1", "heart-expanded-v2",
                        "readmission-minimal-v1", "readmission-expanded-v2"):
            policy = Policy.reference(feature)
            zero = initialize(policy)
            w, b = zero.extract()
            self.assertEqual(w.shape, (1, zero.spec.dimension))
            self.assertEqual(b.shape, (1,))
            for array in (w, b):
                self.assertEqual(array.dtype, np.float64)
                self.assertFalse(array.any())
            w[:] = np.arange(1, w.size+1) / 8
            b[:] = -0.375
            parent = State(zero.spec, zero.config, w, b)
            data = wire.dumps(parent)
            trusted = expected(policy, data)
            copies = []
            for site in ("sim-a", "sim-b", "sim-c"):
                op = replace(trusted, site=site)
                local = restore(data, replace(op), trusted=op)
                local.check(zero.spec)
                self.assertEqual(wire.dumps(local), data)
                copies.append(local)
            self.assertEqual(len({id(s) for s in [parent, *copies]}), 4)
            arrays = [s.extract() for s in [parent, *copies]]
            for i, (coef, bias) in enumerate(arrays):
                np.testing.assert_array_equal(coef, w)
                np.testing.assert_array_equal(bias, b)
                for x, y in arrays[:i]:
                    self.assertFalse(np.shares_memory(x, coef) or np.shares_memory(y, bias))
                coef.fill(-99)
                bias.fill(99)
            for state in [parent, *copies]:
                self.assertEqual(wire.dumps(state), data)
                self.assertEqual(wire.fingerprint(state), trusted.parent_sha256)

    def test_untrusted_parent_and_context(self):
        policy = Policy.reference("heart-expanded-v2")
        zero = initialize(policy)
        data = wire.dumps(zero)
        trusted = expected(policy, data)
        other = Policy.reference("readmission-expanded-v2")
        for key, value in dict(site="sim-b", scenario="quantity-skew", session="other",
                               policy=other, round_number=2, parent_version=0,
                               parent_sha256="0"*64).items():
            with self.assertRaises(ValueError):
                restore(data, replace(trusted, **{key: value}), trusted=trusted)
        forged = data + b" "
        with self.assertRaises(ValueError):
            restore(forged, expected(policy, forged), trusted=trusted)
        with self.assertRaises(ValueError):
            restore(forged, trusted, trusted=trusted)
        for candidate in (other, Policy.reference("heart-minimal-v1")):
            op = expected(candidate, data)
            with self.assertRaises(ValueError):
                restore(data, op, trusted=op)
        different = wire.dumps(State.zero(zero.spec, replace(zero.config, epochs=10)))
        op = expected(policy, different)
        with self.assertRaises(ValueError):
            restore(different, op, trusted=op)

    def test_schema_rejection_even_with_matching_digest(self):
        policy = Policy.reference("heart-minimal-v1")
        data = wire.dumps(initialize(policy))
        base = json.loads(data)
        bad = [b"", b"{", data+b" ", b"x"*(wire.LIMIT+1), b'{"revision":1,'+data[1:]]
        changes = [dict(revision=2), dict(classes=[1, 0]), dict(extra=True), dict(dtype="float32"),
                   dict(feature_sha256="0"*64), dict(feature_id="other"), dict(coef=[[]]),
                   dict(intercept=[]), dict(intercept=["7ff0000000000000"]),
                   dict(coef=[["7ff8000000000000"]*6]), dict(task="diabetes")]
        objects = [base | change for change in changes]
        objects.append({k: v for k, v in base.items() if k != "config"})
        bad.extend(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode() for obj in objects)
        for payload in bad:
            op = expected(policy, payload)
            with self.assertRaises(ValueError):
                restore(payload, op, trusted=op)

    def test_invalid_parameter_arrays(self):
        state = initialize(Policy.reference("diabetes-expanded-v2"))
        w, b = state.extract()
        for x, y in [(w.astype(np.float32), b), (w, b.astype(np.float32)), (w.ravel(), b),
                     (w, b.reshape(1, 1)), (np.full_like(w, np.inf), b), (w, np.array([np.nan]))]:
            with self.assertRaises(ValueError):
                State(state.spec, state.config, x, y)
