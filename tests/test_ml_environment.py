"""M02 environment checks using only synthetic, nonclinical in-memory values."""
import importlib
import importlib.metadata as metadata
import io
from pathlib import Path
import sys
import sysconfig
import unittest


class EnvironmentTests(unittest.TestCase):
    def test_isolation(self):
        self.assertNotEqual(sys.prefix, sys.base_prefix)
        self.assertEqual(sys.implementation.name, "cpython")
        self.assertEqual(sys.version_info[:2], (3, 14))
        self.assertEqual(sysconfig.get_platform(), "win-amd64")
        self.assertFalse(sysconfig.get_config_var("Py_GIL_DISABLED"))
        config = (Path(sys.prefix) / "pyvenv.cfg").read_text(encoding="utf-8")
        self.assertIn("include-system-site-packages = false", config.lower())

    def test_versions_and_imports(self):
        directory = Path(__file__).resolve().parents[1] / "machine_learning"
        pins = (directory / "requirements-ml.txt").read_text().splitlines()
        lock = (directory / "requirements-ml-cp314-win_amd64.lock").read_text().splitlines()
        expected = [line for line in pins if "==" in line]
        self.assertEqual(len(expected), 9)
        self.assertEqual(expected, [line.split()[0] for line in lock if "==" in line])
        aliases = {"scikit-learn": "sklearn", "python-dateutil": "dateutil"}
        installed = {d.name.lower().replace("_", "-") for d in metadata.distributions()}
        self.assertEqual(installed, {"pip"} | {p.split("==")[0] for p in expected})
        for pin in expected:
            name, version = pin.split("==")
            with self.subTest(package=name):
                self.assertEqual(metadata.version(name), version)
                module = importlib.import_module(aliases.get(name, name))
                self.assertTrue(Path(module.__file__).resolve().is_relative_to(Path(sys.prefix)))

    def test_dataframe_csv(self):
        import pandas as pd
        frame = pd.DataFrame({"item": [1, 2], "units": [3, 4]})
        parsed = pd.read_csv(io.StringIO("item,units\n1,3\n2,4\n"))
        pd.testing.assert_frame_equal(frame, parsed)

    def test_numpy(self):
        import numpy as np
        self.assertEqual(np.arange(4) @ np.arange(4), 14)

    def test_scipy(self):
        from scipy.linalg import norm
        self.assertAlmostEqual(norm([3, 4]), 5)

    def test_preprocessing(self):
        import numpy as np
        from sklearn.preprocessing import StandardScaler
        scaled = StandardScaler().fit_transform([[1.0], [3.0]])
        np.testing.assert_allclose(scaled.ravel(), [-1, 1])

    def test_estimator(self):
        from sklearn.linear_model import LinearRegression
        model = LinearRegression().fit([[0], [1], [2]], [1, 3, 5])
        self.assertAlmostEqual(model.predict([[3]])[0], 7)
