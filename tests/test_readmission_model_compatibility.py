"""Registry checks without external records."""
from dataclasses import FrozenInstanceError, replace
from itertools import product
import unittest

import numpy as np

from machine_learning.feature_engineering import readmission as r
from machine_learning.models.config import Config, ReadmissionConfig
from machine_learning.models.state import State, identity


class ReadmissionModels(unittest.TestCase):
    def test_grid(self):
        for rate, alpha, seed in product((.001, .01), (.0001, .001), (42, 123, 2026)):
            cfg = ReadmissionConfig(eta0=rate, alpha=alpha, seed=seed)
            self.assertEqual(cfg.settings(), Config(eta0=rate, alpha=alpha, seed=seed).settings())
            self.assertEqual((cfg.epochs, cfg.threshold), (10, .5))
        with self.assertRaises(FrozenInstanceError):
            cfg.seed = 123

    def test_closed_config(self):
        for key, bad in dict(epochs=[True, 10., 0, 9, 50], seed=[False, 42., 1],
                             eta0=[.1, np.nan], alpha=[.01, np.inf], threshold=[.4, np.nan]).items():
            for value in bad:
                with self.assertRaises(ValueError):
                    ReadmissionConfig(**{key: value})

    def test_registry(self):
        self.assertEqual(r.EXPANDED.outputs[:13], r.MINIMAL.outputs)
        for spec, name, digest in (
            (r.MINIMAL, "readmission-minimal-v1", "9bd1bffd02b3a75f2a32b4abe1b1a3a0c292ddc0b88d71cf72f7bfe4901116d5"),
            (r.EXPANDED, "readmission-expanded-v2", "e04c68f163682a9f885e9a59aed2c1db0c2fc4a34ebdd1e8712cd7663551d1de"),
        ):
            info = identity(spec)
            self.assertEqual((info["feature_id"], info["feature_sha256"]), (name, digest))
            for change in (dict(task="other"), dict(version="9"), dict(features=spec.features[::-1])):
                with self.assertRaises(ValueError):
                    identity(replace(spec, **change))

    def test_parameters(self):
        cfg = ReadmissionConfig()
        for spec, width, size in ((r.MINIMAL, 13, 112), (r.EXPANDED, 25, 208)):
            w, b = State.zero(spec, cfg).extract()
            self.assertEqual((w.shape, b.shape, w.nbytes+b.nbytes), ((1, width), (1,), size))
            self.assertFalse(w.any() or b.any())
            w.fill(.1)
            b.fill(.2)
            state = State(spec, cfg, w, b)
            w.fill(0)
            state.extract()[1].fill(0)
            self.assertTrue((state.extract()[0] == .1).all() and state.extract()[1][0] == .2)
            with self.assertRaises(FrozenInstanceError):
                state.config = cfg
            for weights, bias in ((w.T, b), (w, b[:, None]), (w.astype(np.float32), b),
                                  (w + np.nan, b), (w, b + np.inf)):
                with self.assertRaises(ValueError):
                    State(spec, cfg, weights, bias)
