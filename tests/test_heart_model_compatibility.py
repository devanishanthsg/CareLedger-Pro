"""No observations or fitted artifacts required."""
from dataclasses import FrozenInstanceError, replace
from itertools import product
import unittest

import numpy as np

from machine_learning.feature_engineering import diabetes, heart
from machine_learning.models.config import Config, HeartConfig
from machine_learning.models.state import State, identity


class HeartCompatibility(unittest.TestCase):
    def test_configuration(self):
        for seed, epochs, rate, alpha in product((42, 123, 2026), (10, 50), (.001, .01), (.0001, .001)):
            cfg = HeartConfig(seed=seed, epochs=epochs, eta0=rate, alpha=alpha)
            self.assertEqual(cfg.settings(), Config(seed=seed, eta0=rate, alpha=alpha).settings())
        with self.assertRaises(FrozenInstanceError):
            cfg.epochs = 500
        for key, values in dict(seed=[True, 0, 42.0], epochs=[False, 1, 11, 51, 50.0, 10**9],
                                threshold=[.4, np.nan], eta0=[True, .1, np.inf],
                                alpha=[.01, -1., np.nan]).items():
            for value in values:
                with self.assertRaises(ValueError):
                    HeartConfig(**{key: value})
        with self.assertRaises(ValueError):
            Config(epochs=50)

    def test_registry(self):
        for spec, expected, digest in (
            (heart.MINIMAL, "heart-minimal-v1", "f5204aefc0c6c75943e2c5d9798df4fcb20e31b64a0f0db7196c8c34be4a834b"),
            (heart.EXPANDED, "heart-expanded-v2", "9da9c93c594ea14da65bfb34d83d4578ffe40a72afc655fe6b20653db6eec9d7"),
        ):
            meta = identity(spec)
            self.assertEqual((meta["feature_id"], meta["feature_sha256"], meta["classes"]),
                             (expected, digest, [0, 1]))
            self.assertFalse(set(spec.inputs) & {"ca", "thal", "num"})
            for change in (dict(task="readmission"), dict(version="9"), dict(features=spec.features[::-1])):
                with self.assertRaises(ValueError):
                    identity(replace(spec, **change))

    def test_mixing(self):
        for spec, cfg in ((heart.MINIMAL, Config()), (diabetes.EXPANDED, HeartConfig())):
            with self.assertRaises(ValueError):
                State.zero(spec, cfg)
        for left, right in ((heart.MINIMAL, heart.EXPANDED), (heart.EXPANDED, diabetes.EXPANDED)):
            with self.assertRaises(ValueError):
                State.zero(left, HeartConfig()).check(right)

    def test_parameters(self):
        for spec, width, size in ((heart.MINIMAL, 6, 56), (heart.EXPANDED, 18, 152)):
            cfg = HeartConfig()
            w, b = State.zero(spec, cfg).extract()
            self.assertEqual((w.shape, b.shape, w.nbytes + b.nbytes), ((1, width), (1,), size))
            self.assertFalse(w.any() or b.any())
            state = State(spec, cfg, w, b)
            for array in (w, b, *state.extract()):
                array.fill(3)
            self.assertFalse(any(v.any() for v in state.extract()))
            for coef, bias in ((w.T, b), (w, b[:, None]), (w.astype(np.float32), b),
                               (w + np.inf, b), (w, b + np.nan)):
                with self.assertRaises(ValueError):
                    State(spec, cfg, coef, bias)
