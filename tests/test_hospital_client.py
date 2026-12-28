"""Synthetic client isolation and lifetime tests."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch
import copy
import numpy as np

from federated_learning import hospital_client as h

SPEC = h.source.heart.MINIMAL


class SyntheticClientTests(TestCase):
    def setUp(self):
        self.x = np.ones((2, 6), np.float32)
        self.y = np.array([0, 1], np.uint8)

    def issue(self, site="sim-a", scenario="iid-proxy", spec=SPEC):
        client = h.HospitalClient(site)
        x = np.ones((2, spec.dimension), np.float32)
        scope = client._prepare(scenario, spec, 2, x, self.y, population="synthetic")
        return client, scope

    def test_scope_and_metadata(self):
        for invalid in ("sim-d", "SIM-A", None, 1):
            with self.assertRaises(ValueError):
                h.HospitalClient(invalid)
        client, scope = self.issue()
        self.assertEqual(client.metadata(), dict(site="sim-a", task="heart", state="ready",
                         scenario="iid-proxy", feature="heart-minimal-v1", revision="1"))
        self.assertEqual((scope.width, scope.count, scope.population), (6, 2, "synthetic"))
        for part in ("validation", "testing"):
            with self.assertRaises(PermissionError):
                client.dataset(scope, partition=part)

    def test_foreign_and_forged(self):
        client, scope = self.issue()
        for foreign in (replace(scope), replace(scope, count=4), None, self.issue()[1],
                        self.issue(site="sim-b")[1], self.issue(scenario="quantity-skew")[1],
                        self.issue(spec=h.source.diabetes.EXPANDED)[1],
                        self.issue(spec=h.source.heart.EXPANDED)[1]):
            with self.assertRaises(PermissionError):
                client.dataset(foreign)
        with self.assertRaises(TypeError):
            copy.copy(client)

    def test_lifetime(self):
        client = h.HospitalClient("sim-a")
        self.assertEqual(client.state, "uninitialized")
        def check_preparing(*args):
            self.assertEqual(client.state, "preparing")
            with self.assertRaises(PermissionError):
                client.dataset(None)
            raise ValueError
        with patch.object(h, "_validate", side_effect=check_preparing), self.assertRaises(ValueError):
            client._prepare("iid-proxy", SPEC, 2, self.x, self.y, population="synthetic")
        self.assertEqual(client.state, "failed")
        with self.assertRaises(PermissionError):
            client.dataset(None)
        client, scope = self.issue()
        client.close()
        client.close()
        self.assertEqual(client.state, "closed")
        with self.assertRaises(PermissionError):
            client.dataset(scope)
        with self.assertRaises(PermissionError):
            client._prepare("iid-proxy", SPEC, 2, self.x, self.y, population="synthetic")

    def test_buffer_ownership(self):
        client = h.HospitalClient("sim-a")
        scope = client._prepare("iid-proxy", SPEC, 2, self.x, self.y, population="synthetic")
        self.x.fill(0)
        self.y.fill(1)
        x, y = client.dataset(scope)
        self.assertTrue(x.all())
        self.assertEqual(y.tolist(), [0, 1])
        for array in (x, y):
            with self.assertRaises(ValueError):
                array.setflags(write=True)
        x.shape = (12,)
        self.assertEqual(client.dataset(scope)[0].shape, (2, 6))

    def test_numerical_rejections(self):
        for x in (self.x.astype(float), self.x[:, :-1], self.x.ravel(),
                  self.x * np.nan, self.x * np.inf, self.x[:0]):
            with self.assertRaises(ValueError):
                h._validate(x, self.y, 6, 2)
        for y in (self.y.astype(float), self.y[:, None], self.y[:1], self.y*0, self.y*2):
            with self.assertRaises(ValueError):
                h._validate(self.x, y, 6, 2)
        with self.assertRaises(ValueError):
            self.issue(spec=h.source.diabetes.MINIMAL)
