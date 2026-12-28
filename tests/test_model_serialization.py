"""Strict local artifact tests with synthetic numerical states."""
import json
import unittest

import numpy as np

from machine_learning.feature_engineering.diabetes import MINIMAL, EXPANDED
from machine_learning.models.serialization import Config, State, dumps, loads, fingerprint


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


class LocalJSON(unittest.TestCase):
    def setUp(self):
        self.state = State.zero(MINIMAL)
        self.data = dumps(self.state)

    def test_stable_bytes_and_digest(self):
        self.assertEqual(self.data, dumps(State.zero(MINIMAL)))
        self.assertEqual(fingerprint(self.state),
                         "595b271cc712d6190b89c63182aa79a19058a66676fd7ee35c4b1d81ddbc085b")
        w, b = self.state.extract()
        b[0] = np.nextafter(0.0, 1.0)
        self.assertNotEqual(fingerprint(self.state), fingerprint(State(MINIMAL, Config(), w, b)))

    def test_exact_roundtrip(self):
        for spec in (MINIMAL, EXPANDED):
            w = np.linspace(-1, 1, spec.dimension).reshape(1, -1)
            w[0, :2] = [np.finfo(float).max, np.nextafter(0.0, 1.0)]
            s = State(spec, Config(seed=123, epochs=2, threshold=0.7), w, np.array([-0.125]))
            self.assertEqual(loads(dumps(s), spec), s)
            self.assertEqual(dumps(loads(dumps(s), spec)), dumps(s))

    def test_signed_zero(self):
        w, b = self.state.extract()
        self.assertEqual(dumps(State(MINIMAL, Config(), -w, -b)), self.data)
        with self.assertRaises(ValueError):
            loads(self.data.replace(b'0000000000000000', b'8000000000000000', 1), MINIMAL)

    def test_substitution(self):
        with self.assertRaises(ValueError):
            loads(self.data, EXPANDED)
        for key, value in (("task", "heart"), ("revision", 2), ("revision", True),
                           ("architecture", "other"), ("classes", [1, 0]), ("classes", [False, True]),
                           ("feature_id", "other"), ("feature_revision", "9"),
                           ("dimension", 20), ("feature_sha256", "0" * 64), ("dtype", "float32")):
            with self.assertRaises(ValueError):
                loads(encode(dict(json.loads(self.data), **{key: value})), MINIMAL)

    def test_keys(self):
        for nested in (True, False):
            for extra in (True, False):
                obj = json.loads(self.data)
                target = obj["config"] if nested else obj
                if extra:
                    target["extra"] = 1
                else:
                    target.pop(next(iter(target)))
                with self.assertRaises(ValueError):
                    loads(encode(obj), MINIMAL)
        for raw in (b'{"revision":1,' + self.data[1:],
                    self.data.replace(b'"seed":42', b'"seed":42,"seed":42')):
            with self.assertRaises(ValueError):
                loads(raw, MINIMAL)

    def test_float_format_and_shapes(self):
        for bad in ("7ff0000000000000", "7ff8000000000000", "0", "000000000000000G",
                    "3FF0000000000000", 0.0, None, True, float("nan")):
            obj = json.loads(self.data)
            obj["coef"][0][0] = bad
            with self.assertRaises(ValueError):
                loads(encode(obj), MINIMAL)
        for invalid in ([], [[], []], ["0000000000000000"]):
            with self.assertRaises(ValueError):
                loads(encode(dict(json.loads(self.data), coef=invalid)), MINIMAL)

    def test_invalid_payload(self):
        for raw in (b"", b"[]", b"\xff", b" " + self.data, self.data.ljust(16385),
                    b"[" * 2000 + b"]" * 2000):
            with self.assertRaises(ValueError):
                loads(raw, MINIMAL)
