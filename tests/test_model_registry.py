"""Temporary synthetic stores only. No optimizer or private inputs."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase
from unittest.mock import patch

from federated_learning import model_registry as r
from federated_learning.model_artifacts import Lineage, initial_record
from federated_learning.local_training_config import Policy
from federated_learning.training_identity import Operation
if __package__:
    from .test_model_lifecycle import evidence
else:
    from test_model_lifecycle import evidence


class RegistryTests(TestCase):
    peak = 0

    def setUp(self):
        temp = TemporaryDirectory(prefix="m10-test-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.line = Lineage("fixture", "iid-proxy", "heart-minimal-v1")
        self.zero = initial_record(self.line)
        self.reg = self.open_store()
        self.query = dict(lineage_id=self.line.lineage_id, feature=self.line.feature)
        stage = r._stage

        def measure(root, data):
            path = stage(root, data)
            size = sum(f.stat().st_size for f in self.root.rglob("*") if f.is_file())
            RegistryTests.peak = max(RegistryTests.peak, size)
            self.assertLess(size, 10_000_000)
            return path

        hook = patch.object(r, "_stage", side_effect=measure)
        hook.start()
        self.addCleanup(hook.stop)

    @classmethod
    def tearDownClass(cls):
        print("Registry peak staged bytes", cls.peak)

    def open_store(self):
        return r.Registry(self.root, self.line)

    def advance(self):
        self.reg.initialize(self.zero)
        self.inputs = evidence(self.zero)
        return self.reg.publish("first", *self.inputs)

    def test_initialize(self):
        with self.assertRaises(ValueError):
            self.reg.recover()
        self.assertEqual(self.reg.initialize(self.zero), self.zero)
        first = self.advance()
        self.assertEqual(self.open_store().initialize(self.zero), self.zero)
        self.assertEqual(self.reg.get(**self.query), first)
        with self.assertRaises(ValueError):
            self.reg.initialize(replace(self.zero, lineage_id="0"*64))

    def test_profiles_and_distribution(self):
        for feature, width in (("heart-minimal-v1", 6), ("heart-expanded-v2", 18),
                               ("diabetes-expanded-v2", 20), ("readmission-minimal-v1", 13),
                               ("readmission-expanded-v2", 25)):
            with self.subTest(feature=feature), TemporaryDirectory(dir=self.root) as tmp:
                line = replace(self.line, feature=feature)
                store = r.Registry(tmp, line)
                zero = store.initialize(initial_record(line))
                first = store.publish("pair", *evidence(zero, partial=True))
                data = (Path(tmp) / ("model-" + first.fingerprint)).read_bytes()
                self.assertEqual(sha256(data).hexdigest(), first.fingerprint)
                self.assertEqual(data, first.artifact.payload)
                op = Operation(session=line.session, scenario=line.scenario, site="sim-a",
                               policy=Policy.reference(feature), parent_version=1,
                               round_number=8, parent_sha256=first.fingerprint)
                other = replace(op, site="sim-b")
                a = store.distribute(op, trusted=replace(op))
                b = store.distribute(other, trusted=replace(other))
                self.assertIsNot(a, b)
                w, bias = a.extract()
                self.assertEqual((w.shape, bias.shape), ((1, width), (1,)))
                w.fill(99)
                self.assertFalse((b.extract()[0] == 99).any())
                self.assertEqual(store.recover()[-1], first)

    def test_wrong_distribution(self):
        first = self.advance()
        op = evidence(first, 8)[1].expected[0].operation
        for change in (dict(policy=Policy.reference("heart-expanded-v2")),
                       dict(parent_version=0), dict(parent_sha256="0"*64),
                       dict(session="other"), dict(round_number=7)):
            bad = replace(op, **change)
            with self.assertRaises(ValueError):
                self.reg.distribute(bad, trusted=bad)
        with self.assertRaises(ValueError):
            self.reg.distribute(op, trusted=replace(op, site="sim-b"))

    def test_reopen_and_deduplicate(self):
        first = self.advance()
        files = {p: p.read_bytes() for p in self.root.iterdir() if p.name != "HEAD"}
        second = self.open_store().publish("second", *evidence(first, 9))
        for path, data in files.items():
            self.assertEqual(path.read_bytes(), data)
        self.assertEqual(first.fingerprint, second.fingerprint)
        self.assertEqual(len(list(self.root.glob("model-*"))), 2)
        store = self.open_store()
        self.assertEqual(store.publish("first", *self.inputs), first)
        self.assertEqual(store.recover(), (self.zero, first, second))
        self.assertEqual(store.get(**self.query, version=1), first)
        self.assertEqual(store.get(**self.query), second)
        for index in (True, -1, 3):
            with self.assertRaises(ValueError):
                store.get(**self.query, version=index)

    def test_conflicts_and_forgery(self):
        first = self.advance()
        changed = evidence(self.zero, values=(0, 2, 4))
        self.assertEqual(first.fingerprint, changed[0].fingerprint)
        model, ctx, rows = evidence(first, 9)
        for key, batch in (("first", changed), ("other", changed), ("stale", self.inputs),
                           ("first", (model, ctx, rows)),
                           ("new", (replace(model, total=1), ctx, rows))):
            with self.assertRaises(ValueError):
                self.open_store().publish(key, *batch)
        self.assertEqual(self.reg.recover()[-1], first)

    def test_corruption(self):
        first = self.advance()
        head = self.root / "HEAD"
        version = self.root / ("version-" + json.loads(head.read_bytes())["tip"])
        for path in (self.root / ("model-" + first.fingerprint), version,
                     self.root / ("manifest-" + first.manifest.digest), head):
            data = path.read_bytes()
            for damaged in (b"{", data + b" ", b"x"*16385):
                path.write_bytes(damaged)
                with self.assertRaises(ValueError):
                    self.open_store().recover()
                self.assertEqual(path.read_bytes(), damaged)
            path.write_bytes(data)
        ancestor = self.root / ("version-" + json.loads(version.read_bytes())["previous"])
        ancestor.unlink()
        with self.assertRaises(ValueError):
            self.reg.initialize(self.zero)

    def test_rehashed_parent_tampering(self):
        self.advance()
        head = self.root / "HEAD"
        pointer = json.loads(head.read_bytes())
        version = json.loads((self.root / ("version-" + pointer["tip"])).read_bytes())
        version["parent_version"] = 8
        raw = r._canonical(version)
        pointer["tip"] = r._sha(raw)
        (self.root / ("version-" + pointer["tip"])).write_bytes(raw)
        del pointer["checksum"]
        head.write_bytes(r._canonical(dict(pointer, checksum=r._sha(r._canonical(pointer)))))
        with self.assertRaises(ValueError):
            self.reg.recover()

    def test_paths_and_errors(self):
        self.advance()
        for value in ("../private-marker", str(self.root), "a"*63):
            with self.assertRaises(ValueError) as error:
                self.reg.get(lineage_id=value, feature=self.line.feature)
            self.assertNotIn(value, str(error.exception))
        with self.assertRaises(ValueError):
            r.Registry(self.root / "..", self.line)
        with self.assertRaises(ValueError):
            self.reg.get(lineage_id=self.line.lineage_id, feature="other")
        head = self.root / "HEAD"
        head.rename(self.root / "saved")
        head.mkdir()
        with self.assertRaises(ValueError):
            self.reg.recover()

    def test_staging_and_orphans(self):
        self.reg.initialize(self.zero)
        inputs = evidence(self.zero)
        with patch.object(r.os, "fsync", side_effect=OSError):
            with self.assertRaises(ValueError):
                self.reg.publish("one", *inputs)
        self.assertTrue(list(self.root.glob("stage-*")))
        self.assertEqual(self.open_store().recover(), (self.zero,))
        with patch.object(r.os, "replace", side_effect=OSError):
            with self.assertRaises(r.Unconfirmed):
                self.reg.publish("one", *inputs)
        self.assertEqual(len(list(self.root.glob("version-*"))), 2)
        self.assertEqual(self.open_store().recover(), (self.zero,))
        with self.assertRaises(ValueError):
            self.reg.get(**self.query, version=1)
        self.assertEqual(self.reg.publish("one", *inputs).version, 1)

    def test_after_commit(self):
        self.reg.initialize(self.zero)
        inputs = evidence(self.zero)
        swap = os.replace

        def uncertain(src, dst):
            swap(src, dst)
            raise OSError

        with patch.object(r.os, "replace", side_effect=uncertain):
            with self.assertRaises(r.Unconfirmed):
                self.reg.publish("one", *inputs)
        reopened = self.open_store()
        first = reopened.get(**self.query)
        self.assertEqual(first.version, 1)
        self.assertEqual(reopened.publish("one", *inputs), first)
        self.assertEqual(len(reopened.recover()), 2)

    def test_storage_and_collision(self):
        self.reg.initialize(self.zero)
        inputs = evidence(self.zero)
        with patch.object(r.shutil, "disk_usage") as usage:
            usage.return_value.free = 1
            with self.assertRaises(ValueError):
                self.reg.publish("one", *inputs)
        path = self.root / ("model-" + inputs[0].fingerprint)
        path.write_bytes(b"conflict")
        with self.assertRaises(ValueError):
            self.reg.publish("one", *inputs)
        self.assertEqual(path.read_bytes(), b"conflict")
        self.assertEqual(self.reg.recover(), (self.zero,))

    def test_concurrent_handles(self):
        self.reg.initialize(self.zero)
        inputs = evidence(self.zero)
        gate = Barrier(2)

        def publish(key):
            handle = self.open_store()
            gate.wait(timeout=15)
            try:
                return handle.publish(key, *inputs)
            except ValueError:
                return None

        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(publish, ("one", "two")))
        self.assertEqual(outcomes.count(None), 1)
        self.assertIn(self.reg.get(**self.query), outcomes)
        self.assertEqual(len(self.reg.recover()), 2)
