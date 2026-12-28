import json
import unittest

import numpy as np

from machine_learning.feature_engineering import diabetes, heart
from machine_learning.models.config import HeartConfig
from machine_learning.models.serialization import State, dumps, loads, fingerprint


class HeartSerialization(unittest.TestCase):
    def test_round_trip(self):
        for spec in (heart.MINIMAL, heart.EXPANDED):
            for epochs in (10, 50):
                cfg = HeartConfig(epochs=epochs)
                state = State(spec, cfg, np.linspace(-.5, .5, spec.dimension)[None, :], np.array([.1]))
                raw = dumps(state)
                restored = loads(raw, spec)
                self.assertIs(type(restored.config), HeartConfig)
                self.assertEqual(restored.config, cfg)
                self.assertEqual(dumps(restored), raw)
                self.assertEqual(fingerprint(restored), fingerprint(state))
                for x, y in zip(restored.extract(), state.extract(), strict=True):
                    np.testing.assert_array_equal(x, y)

    def test_substitution(self):
        states = [State.zero(heart.MINIMAL, HeartConfig()), State.zero(heart.EXPANDED, HeartConfig()),
                  State.zero(diabetes.MINIMAL), State.zero(diabetes.EXPANDED)]
        for state in states:
            for other in states:
                if other is not state:
                    with self.assertRaises(ValueError):
                        loads(dumps(state), other.spec)

    def test_forgery(self):
        raw = dumps(State.zero(heart.MINIMAL, HeartConfig()))
        for field, value in (("epochs", 11), ("seed", True), ("threshold", (.25).hex()),
                             ("feature_sha256", "0"*64), ("classes", [1, 0]), ("revision", 2)):
            obj = json.loads(raw)
            target = obj if field in obj else obj["config"]
            target[field] = value
            with self.assertRaises(ValueError):
                loads(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode(), heart.MINIMAL)
