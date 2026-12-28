"""In-memory revision-one payload checks."""
import hashlib
import json
import unittest

from machine_learning.feature_engineering import readmission as r, diabetes, heart
from machine_learning.models.config import Config, HeartConfig, ReadmissionConfig
from machine_learning.models.state import State
from machine_learning.models import serialization as codec


class ReadmissionSerialization(unittest.TestCase):
    def test_canonical(self):
        for spec in (r.MINIMAL, r.EXPANDED):
            cfg = ReadmissionConfig(seed=2026, eta0=.01, alpha=.001)
            w, b = State.zero(spec, cfg).extract()
            w[0, -1], b[0] = .11, -.13
            state = State(spec, cfg, w, b)
            raw = codec.dumps(state)
            w[0, 0] = -0.
            self.assertEqual(codec.dumps(State(spec, cfg, w, b)), raw)
            loaded = codec.loads(raw, spec)
            self.assertIs(type(loaded.config), ReadmissionConfig)
            self.assertEqual(loaded, state)
            self.assertEqual(codec.dumps(loaded), raw)
            self.assertEqual(codec.fingerprint(loaded), hashlib.sha256(raw).hexdigest())
            self.assertLessEqual(len(raw), 16384)

    def test_malformed(self):
        for spec in (r.MINIMAL, r.EXPANDED):
            raw = codec.dumps(State.zero(spec, ReadmissionConfig()))
            for key, value in dict(revision=2, dimension=1, feature_sha256="0"*64,
                                   coef=[[]], classes=[1, 0]).items():
                obj = dict(json.loads(raw), **{key: value})
                with self.assertRaises(ValueError):
                    codec.loads(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode(), spec)
            for data in (raw+b" ", raw.ljust(16385), raw.replace(b'"epochs":10', b'"epochs":50')):
                with self.assertRaises(ValueError):
                    codec.loads(data, spec)

    def test_substitutions(self):
        for spec in (r.MINIMAL, r.EXPANDED):
            state = State.zero(spec, ReadmissionConfig())
            for other in (r.MINIMAL, r.EXPANDED, diabetes.MINIMAL, diabetes.EXPANDED, heart.MINIMAL, heart.EXPANDED):
                if other == spec:
                    continue
                with self.assertRaises(ValueError):
                    state.check(other)
                with self.assertRaises(ValueError):
                    codec.loads(codec.dumps(state), other)
                if other.task != r.TASK:
                    cfg = HeartConfig() if other.task == "heart" else Config()
                    with self.assertRaises(ValueError):
                        State.zero(other, state.config)
                    with self.assertRaises(ValueError):
                        State.zero(spec, cfg)
                    with self.assertRaises(ValueError):
                        codec.loads(codec.dumps(State.zero(other, cfg)), spec)
