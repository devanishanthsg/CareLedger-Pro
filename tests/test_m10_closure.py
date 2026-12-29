"""Pin the documented disk contract across publication, reopening and M08 restore."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from federated_learning import model_registry as registry
from federated_learning.contribution_manifest import build_manifest
from federated_learning.model_artifacts import Lineage, initial_record
from machine_learning.models import serialization as wire
if __package__:
    from .test_model_lifecycle import evidence
else:
    from test_model_lifecycle import evidence


class Closure(TestCase):
    def test_published_contract(self):
        line = Lineage("closure", "iid-proxy", "heart-minimal-v1")
        zero = initial_record(line)
        inputs = evidence(zero)
        manifest = build_manifest(*inputs, lineage=line)
        sizes = []
        stage = registry._stage

        def measure(root, data):
            path = stage(root, data)
            sizes.append(sum(item.stat().st_size for item in root.iterdir()))
            return path

        with TemporaryDirectory(prefix="m10-closure-") as temp:
            root = Path(temp)
            store = registry.Registry(root, line)
            with patch.object(registry, "_stage", side_effect=measure):
                store.initialize(zero)
                accepted = store.publish("closure", *inputs, manifest=manifest)
            print("Closure peak staged bytes", max(sizes))
            self.assertLess(max(sizes), 10_000_000)
            head = json.loads((root / "HEAD").read_bytes())
            self.assertEqual(head["schema"], "careledger-local-head-v1")
            version = json.loads((root / ("version-" + head["tip"])).read_bytes())
            self.assertEqual(version["schema"], "careledger-local-version-v1")
            self.assertEqual(version["record_id"], accepted.record_id)
            descriptor = (root / ("line-" + version["lineage_id"])).read_bytes()
            self.assertEqual(json.loads(descriptor)["schema"], "careledger-lineage-v1")
            provenance = (root / ("manifest-" + version["manifest"])).read_bytes()
            self.assertEqual(json.loads(provenance)["schema"], "careledger-contributions-v1")
            self.assertEqual(provenance, manifest.payload)
            payload = (root / ("model-" + version["artifact"])).read_bytes()
            self.assertEqual(payload, inputs[0].payload)
            reopened = registry.Registry(root, Lineage.decode(descriptor))
            op = inputs[1].expected[0].operation
            with self.assertRaises(ValueError):
                reopened.distribute(op, trusted=op)
            from dataclasses import replace
            next_op = replace(op, parent_version=1, parent_sha256=inputs[0].fingerprint,
                              round_number=8)
            restored = reopened.distribute(next_op, trusted=replace(next_op))
            self.assertEqual(wire.dumps(restored), payload)
