import unittest

from machine_learning.models.config import Config


class Configuration(unittest.TestCase):
    def test_closed_settings(self):
        c = Config()
        self.assertEqual((c.epochs, c.threshold, c.seed), (10, 0.5, 42))
        self.assertEqual(c.settings(), dict(
            loss="log_loss", penalty="l2", learning_rate="constant", eta0=0.001,
            alpha=0.0001, fit_intercept=True, average=False, warm_start=False,
            early_stopping=False, shuffle=False, class_weight=None, n_jobs=1,
            random_state=42, max_iter=1, tol=None))

    def test_invalid_numeric_parameters(self):
        for key in ("eta0", "alpha", "threshold"):
            for bad in (True, 0, -0.5, 1.0, float("nan"), float("inf"), "0.001"):
                with self.assertRaises(ValueError):
                    Config(**{key: bad})

    def test_seed_and_budget(self):
        for key, bad in (("seed", 0), ("seed", 42.0), ("seed", True),
                         ("epochs", True), ("epochs", 11), ("epochs", 0), ("epochs", 2.0)):
            with self.assertRaises(ValueError):
                Config(**{key: bad})
        self.assertEqual(Config(seed=2026, eta0=0.01, alpha=0.001).seed, 2026)

    def test_unsupported_options(self):
        for key in ("average", "shuffle", "warm_start", "class_weight", "loss", "early_stopping"):
            with self.assertRaises(TypeError):
                Config(**{key: True})
