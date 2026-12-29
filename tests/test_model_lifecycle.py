"""M10 in-memory transitions using only constructed synthetic states."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json
from threading import Barrier
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from federated_learning import admission as a, contribution_manifest as cm
from federated_learning.aggregation import aggregate
from federated_learning.local_training import Result
from federated_learning.local_training_config import Policy
from federated_learning.model_artifacts import Lineage, initial_record
from federated_learning.model_lifecycle import Lifecycle, _next
from federated_learning.training_identity import Operation
from machine_learning.models import serialization as wire
from machine_learning.models.state import State


def evidence(parent, number=7, values=(1, 2, 3), counts=(2, 2, 2), partial=False, **changes):
    line = parent.lineage
    base = parent.artifact.state()
    roster, rows = [], []
    for site, value, n in zip(a.SITES, values, counts, strict=True):
        op = Operation(session=line.session, site=site, scenario=line.scenario,
                       policy=Policy.reference(line.feature), round_number=number,
                       parent_version=parent.version, parent_sha256=parent.fingerprint)
        op = replace(op, **changes)
        roster.append(a.Expected(op, n))
        state = State(base.spec, base.config, np.full((1, base.spec.dimension), value, float),
                      np.array([value], float))
        result = Result(op, state, wire.fingerprint(state), n, 0.0)
        rows.append(a.Contribution(result, "completed", "full", 1, n))
    ctx = a.Context(tuple(roster), partial)
    if partial:
        rows.pop()
    return aggregate(ctx, rows), ctx, rows


class LifecycleTests(TestCase):
    def setUp(self):
        self.line = Lineage("sample", "iid-proxy", "heart-minimal-v1")
        self.zero = initial_record(self.line)
        self.life = Lifecycle(self.zero, expected=self.line)

    def reject(self, *args, **kwargs):
        before = self.life.records
        with self.assertRaises(ValueError) as error:
            self.life.accept(*args, **kwargs)
        self.assertNotIn("private-marker", str(error.exception))
        self.assertEqual(before, self.life.records)
        self.assertEqual(self.life.head, before[-1])

    def test_origin(self):
        self.assertEqual(self.life.records, (self.zero,))
        with self.assertRaises(ValueError):
            Lifecycle(replace(self.zero, lineage_id="0"*64), expected=self.line)
        with self.assertRaises(ValueError):
            Lifecycle(self.zero, expected=replace(self.line, session="other"))

    def test_profiles(self):
        for feature, width in (("diabetes-expanded-v2", 20), ("heart-minimal-v1", 6),
                               ("heart-expanded-v2", 18), ("readmission-minimal-v1", 13),
                               ("readmission-expanded-v2", 25)):
            with self.subTest(feature=feature):
                line = replace(self.line, feature=feature)
                start = initial_record(line)
                life = Lifecycle(start, expected=line)
                inputs = evidence(start, 0)
                first = life.accept("first", *inputs)
                self.assertTrue(life.verify_successor(first, *inputs))
                self.assertEqual(first.version_id, (line.lineage_id, 1))
                self.assertEqual(first.parent_sha256, start.fingerprint)
                self.assertEqual(first.producing_round, 0)
                w, b = first.artifact.state().extract()
                self.assertEqual((w.shape, b.shape), ((1, width), (1,)))
                self.assertEqual((w.dtype, b.dtype), (np.float64, np.float64))
                self.assertTrue(np.all(w == 2) and b[0] == 2)
                self.assertLessEqual(len(first.artifact.payload), 16384)
                self.assertEqual(first.artifact.serialization_revision, 1)

    def test_history_and_replay(self):
        inputs = evidence(self.zero)
        first = self.life.accept("one", *inputs)
        self.assertEqual(first, self.life.accept("one", *inputs))
        second = self.life.accept("two", *evidence(first, 90000))
        self.assertEqual(second.parent_record_id, first.record_id)
        self.assertEqual(second.version, 2)
        self.assertEqual(second.producing_round, 90000)
        self.assertEqual(first.fingerprint, second.fingerprint)
        self.assertNotEqual(first.record_id, second.record_id)
        self.assertEqual(first, self.life.accept("one", *inputs))
        self.assertEqual(self.life.records, (self.zero, first, second))
        self.reject("stale", *inputs)
        self.reject("two", *inputs)
        with self.assertRaises(FrozenInstanceError):
            first.version = 5
        with self.assertRaises(AttributeError):
            self.life.head = first
        object.__setattr__(first.artifact, "payload", b"")
        self.assertTrue(self.life.verify_successor(self.life.records[1], *inputs))
        with self.assertRaises(ValueError):
            self.life.verify_successor(first, *inputs)

    def test_manifest(self):
        model, ctx, rows = evidence(self.zero, counts=(3, 4, 5))
        m = cm.build_manifest(model, ctx, rows, lineage=self.line)
        doc = json.loads(m.payload)
        self.assertEqual(doc["schema"], "careledger-contributions-v1")
        self.assertEqual(doc["total"], 12)
        self.assertEqual(doc["candidate_sha256"], model.fingerprint)
        self.assertEqual(doc["contributors"], [
            dict(site=r.result.operation.site, observations=r.result.observations,
                 update_sha256=sha256(wire.dumps(r.result.state)).hexdigest()) for r in rows])
        self.assertEqual(m.digest, sha256(m.payload).hexdigest())
        self.assertEqual(m.payload, json.dumps(doc, sort_keys=True, separators=(",", ":")).encode())
        reverse = replace(ctx, expected=ctx.expected[::-1])
        self.assertTrue(cm.verify_manifest(m, model, reverse, rows[::-1], lineage=self.line))
        self.assertEqual(m, self.life.accept("ok", model, ctx, rows, manifest=m).manifest)

    def test_fraud(self):
        inputs = evidence(self.zero)
        m = cm.build_manifest(*inputs, lineage=self.line)
        self.reject("bad", *inputs, manifest=replace(m, digest="0"*64))
        for data in (m.payload + b" ", b'{"total":6,' + m.payload[1:],
                     b'{"extra":1,' + m.payload[1:], b"x"*16385, b"{",
                     m.payload.replace(b'"total":6', b'"total":true'),
                     m.payload.replace(b'"observations":2', b'"observations":9'),
                     m.payload.replace(b"sim-a", b"sim-c"),
                     m.payload.replace(b'"update_sha256":"', b'"update_sha256":"0')):
            self.assertNotEqual(data, m.payload)
            forged = cm.Manifest(data, sha256(data).hexdigest())
            with self.assertRaises(ValueError):
                cm.verify_manifest(forged, *inputs, lineage=self.line)
        self.reject("bad", *inputs, manifest=forged)

    def test_independently_valid_wrong_contexts(self):
        for change in (dict(session="other"), dict(scenario="quantity-skew"),
                       dict(parent_version=1), dict(parent_sha256="0"*64)):
            self.reject("wrong", *evidence(self.zero, **change))
        for feature in ("heart-expanded-v2", "diabetes-expanded-v2"):
            other = initial_record(replace(self.line, feature=feature))
            self.reject("wrong", *evidence(other, parent_sha256=self.zero.fingerprint))

    def test_conflicts(self):
        inputs = evidence(self.zero)
        first = self.life.accept("same", *inputs)
        changed = evidence(self.zero, values=(0, 2, 4))
        self.assertEqual(inputs[0].payload, changed[0].payload)
        self.assertNotEqual(first.manifest, cm.build_manifest(*changed, lineage=self.line))
        self.reject("same", *changed)
        self.reject("different", *changed)
        self.reject("new", *evidence(self.zero, values=(4, 5, 6)))
        for number in (7, 6):
            self.reject("round", *evidence(first, number))

    def test_partial_and_retry_authority(self):
        model, ctx, rows = evidence(self.zero, partial=True)
        self.assertEqual(len(model.sites), 2)
        first = self.life.accept("pair", model, ctx, rows)
        self.reject("pair", model, replace(ctx, partial=False), rows)
        roster = ctx.expected[:2] + (replace(ctx.expected[2], observations=8),)
        self.reject("pair", model, replace(ctx, expected=roster), rows)
        self.reject("pair", replace(model, total=5), ctx, rows)
        self.assertEqual(self.life.head, first)

    def test_frozen_inputs(self):
        model, ctx, rows = evidence(self.zero)
        m = cm.build_manifest(model, ctx, rows, lineage=self.line)
        verify = cm.verify_candidate

        def mutate(*args, **kwargs):
            rows.clear()
            object.__setattr__(model, "payload", b"")
            object.__setattr__(ctx.expected[0], "observations", 11)
            return verify(*args, **kwargs)

        with patch.object(cm, "verify_candidate", side_effect=mutate):
            first = self.life.accept("frozen", model, ctx, rows)
        self.assertEqual(m, first.manifest)
        self.assertEqual(first.artifact.payload, evidence(self.zero)[0].payload)

    def test_fail_closed(self):
        model, ctx, rows = evidence(self.zero)
        self.reject("private-marker!", model, ctx, rows)
        self.reject("x", replace(model, fingerprint="private-marker"), ctx, rows)
        self.reject("x", replace(model, parent_version=False), ctx, rows)
        self.reject("x", model, ctx, rows[:1])
        with patch.object(cm, "verify_candidate", return_value=False):
            self.reject("x", model, ctx, rows)
        with patch("federated_learning.model_lifecycle._digest", side_effect=ValueError):
            self.reject("x", model, ctx, rows)
        self.assertEqual(self.life.accept("x", model, ctx, rows).version, 1)

    def test_bounds(self):
        self.assertEqual(_next(2**32 - 2), 2**32 - 1)
        for bad in (-1, True, np.int64(1), 1., 2**32 - 1, 2**32):
            with self.assertRaises(ValueError):
                _next(bad)

    def test_competing(self):
        barrier = Barrier(2)
        inputs = evidence(self.zero)

        def submit(key):
            barrier.wait(timeout=10)
            try:
                return self.life.accept(key, *inputs)
            except ValueError:
                return None

        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(submit, ("left", "right")))
        self.assertEqual(outcomes.count(None), 1)
        self.assertIn(self.life.head, outcomes)
        self.assertEqual(len(self.life.records), 2)
