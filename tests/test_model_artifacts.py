"""Synthetic initialization and restoration only. No optimizer or persistent store."""
from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json
from unittest import TestCase

import numpy as np

from federated_learning import model_artifacts as m
from federated_learning.global_state import initialize
from federated_learning.local_training_config import Policy
from federated_learning.training_identity import Operation
from machine_learning.models import serialization as wire
from machine_learning.models.state import State, identity


def encode(doc):
    return json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("ascii")


class ModelArtifacts(TestCase):
    def setUp(self):
        self.line = m.Lineage("fixture", "iid-proxy", "heart-minimal-v1")
        self.record = m.initial_record(self.line)
        self.art = self.record.artifact

    def test_profiles_and_restore(self):
        ids = set()
        for feature, width, name in (("diabetes-expanded-v2", 20, "Config"),
                                     ("heart-minimal-v1", 6, "HeartConfig"),
                                     ("heart-expanded-v2", 18, "HeartConfig"),
                                     ("readmission-minimal-v1", 13, "ReadmissionConfig"),
                                     ("readmission-expanded-v2", 25, "ReadmissionConfig")):
            with self.subTest(feature=feature):
                line = replace(self.line, feature=feature)
                record = m.initial_record(line)
                ids.add(record.lineage_id)
                policy = Policy.reference(feature)
                parent = initialize(policy)
                payload = wire.dumps(parent)
                self.assertEqual(record.artifact.payload, payload)
                self.assertEqual(record.fingerprint, sha256(payload).hexdigest())
                self.assertEqual(record.version_id, (line.lineage_id, 0))
                self.assertEqual(record.origin, "m08-zero-v1")
                self.assertEqual((record.parent_version, record.parent_sha256,
                                  record.producing_round), (None, None, None))
                self.assertEqual(m.verify_initial(record, expected=line), record)
                op = Operation(session="fixture", scenario="iid-proxy", policy=policy,
                               round_number=7, site="sim-c", parent_version=0,
                               parent_sha256=wire.fingerprint(parent))
                restored = m.restore_initial(record, replace(op), expected=line, trusted=op)
                self.assertEqual(wire.dumps(restored), payload)
                self.assertEqual(type(restored.config).__name__, name)
                info = identity(restored.spec)
                self.assertEqual((info["architecture"], info["revision"], info["classes"],
                                  policy.version), ("binary-logistic", 1, [0, 1], 1))
                w, b = restored.extract()
                self.assertEqual((w.shape, b.shape), ((1, width), (1,)))
                for array in (w, b):
                    self.assertEqual(array.dtype, np.float64)
                    self.assertFalse(array.any())
                    self.assertFalse(np.signbit(array).any())
                    array.fill(1)
                self.assertEqual(wire.dumps(record.artifact.state()), payload)
        self.assertEqual(len(ids), 5)

    def test_identity_separation(self):
        self.assertEqual(m.initial_record(self.line), self.record)
        for change in (dict(session="independent"), dict(scenario="quantity-skew")):
            other = m.initial_record(replace(self.line, **change))
            self.assertEqual(other.artifact, self.art)
            self.assertNotEqual(other.version_id, self.record.version_id)
            with self.assertRaises(ValueError):
                m.verify_initial(other, expected=self.line)

    def test_descriptor_roundtrip(self):
        data = self.line.canonical()
        self.assertEqual(data, encode(json.loads(data)))
        self.assertEqual(m.Lineage.decode(data), self.line)
        self.assertEqual(sha256(data).hexdigest(), self.record.lineage_id)
        self.assertNotEqual(self.record.lineage_id, self.record.fingerprint)
        self.assertEqual(json.loads(data)["policy_id"], Policy.reference(self.line.feature).fingerprint)

    def test_invalid_identifiers(self):
        for session in ("", "A", "a"*65, "a/b", "a\n", 1, False):
            with self.assertRaises(ValueError):
                replace(self.line, session=session)
        for change in (dict(scenario="other"), dict(feature="diabetes-minimal-v1")):
            with self.assertRaises(ValueError):
                replace(self.line, **change)

    def test_descriptor_substitutions(self):
        data = self.line.canonical()
        obj = json.loads(data)
        for key in obj:
            missing = dict(obj)
            del missing[key]
            with self.assertRaises(ValueError):
                m.Lineage.decode(encode(missing))
        for key, value in (("policy_id", "0"*64), ("feature_sha256", "f"*64),
                           ("carrier", {}), ("schema", "other"), ("revision", 1),
                           ("task", "diabetes"), ("serialization_revision", True),
                           ("aggregation_policy", "unknown"), ("extra", 1)):
            with self.assertRaises(ValueError):
                m.Lineage.decode(encode({**obj, key: value}))
        for bad in (data+b" ", b'{"session":"fixture",' + data[1:], b"{}", b"[]",
                    b"!", b"x"*4097, bytearray(data)):
            with self.assertRaises(ValueError):
                m.Lineage.decode(bad)

    def test_forged_version(self):
        for key, value in (("version", False), ("version", 1), ("origin", "other"),
                           ("parent_version", 0), ("parent_sha256", "0"*64),
                           ("producing_round", 0), ("lineage_id", "1"*64)):
            forged = deepcopy(self.record)
            object.__setattr__(forged, key, value)
            with self.assertRaisesRegex(ValueError, "^invalid initial record$"):
                m.verify_initial(forged, expected=self.line)

    def test_artifact_metadata(self):
        for change in (dict(carrier_bytes=b"{}"), dict(serialization_revision=True),
                       dict(feature="heart-expanded-v2"), dict(fingerprint="0"*64),
                       dict(payload=bytearray(self.art.payload)), dict(payload=self.art.payload+b"!")):
            with self.assertRaises(ValueError):
                replace(self.art, **change)

    def test_rehashed_malformed_payloads(self):
        data = self.art.payload
        obj = json.loads(data)
        malformed = [b"private-test-marker", data+b" ", b"x"*(wire.LIMIT+1)]
        for key, value in (("coef", [[]]), ("intercept", []), ("dtype", "float32"),
                           ("classes", [1, 0]), ("revision", 2),
                           ("coef", [["7ff8000000000000"]*6]), ("intercept", ["7ff0000000000000"])):
            malformed.append(encode({**obj, key: value}))
        for bad in malformed:
            with self.assertRaises(ValueError) as error:
                replace(self.art, payload=bad, fingerprint=sha256(bad).hexdigest())
            self.assertNotIn("private-test-marker", str(error.exception))

    def test_wrong_valid_carrier(self):
        state = self.art.state()
        wrong = State(state.spec, replace(state.config, epochs=10), *state.extract())
        with self.assertRaises(ValueError):
            replace(self.art, payload=wire.dumps(wrong), fingerprint=wire.fingerprint(wrong))

    def test_rehashed_nonzero_record(self):
        state = self.art.state()
        for index in (0, 1):
            parts = state.extract()
            parts[index].flat[0] = 0.25
            other = State(state.spec, state.config, *parts)
            artifact = replace(self.art, payload=wire.dumps(other), fingerprint=wire.fingerprint(other))
            with self.assertRaises(ValueError):
                m.verify_initial(replace(self.record, artifact=artifact), expected=self.line)

    def test_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            self.art.payload = b""
        self.assertIsNot(self.art.state(), self.art.state())
        self.art.state().extract()[0].fill(9)
        self.assertFalse(self.art.state().extract()[0].any())

    def test_operation_rejection(self):
        policy = Policy.reference(self.line.feature)
        op = Operation(session="fixture", scenario="iid-proxy", policy=policy, round_number=7,
                       site="sim-a", parent_version=0, parent_sha256=wire.fingerprint(initialize(policy)))
        for change in (dict(site="sim-b"), dict(round_number=8), dict(parent_version=1),
                       dict(parent_sha256="0"*64), dict(session="other"), dict(scenario="quantity-skew"),
                       dict(policy=Policy.reference("heart-expanded-v2"))):
            altered = replace(op, **change)
            with self.assertRaises(ValueError):
                m.restore_initial(self.record, altered, expected=self.line, trusted=op)
            if not ({"site", "round_number"} & change.keys()):
                with self.assertRaises(ValueError):
                    m.restore_initial(self.record, altered, expected=self.line, trusted=altered)
