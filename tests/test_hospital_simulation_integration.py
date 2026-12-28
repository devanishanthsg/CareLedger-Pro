"""M07 integration using synthetic fixtures and tracked public evidence only."""
from copy import deepcopy
from dataclasses import asdict
import json
from pathlib import Path
from unittest import TestCase

from federated_learning import scoped_dataset as d
from federated_learning.hospital_simulation_verification import reconcile
from tests.test_scoped_dataset import Synthetic
from tests.test_hospital_partitioning import synthetic

DOCS = Path(__file__).resolve().parents[1] / "docs/m07"


class SimulationIntegration(TestCase):
    def test_published_synthetic_fingerprints(self):
        evidence = json.loads((DOCS / "synthetic-allocation-evidence.json").read_bytes())
        self.assertTrue(evidence["synthetic"])
        self.assertEqual([r["scenario"] for r in evidence["cases"]], list(d.source.SCENARIOS))
        for case in evidence["cases"]:
            result = d.engine.allocate(reversed(synthetic()), case["scenario"])
            self.assertEqual(result.fingerprint, case["sha256"])
            self.assertEqual(json.loads(json.dumps([asdict(r) for r in result.summaries],
                                                   default=str)), case["sites"])

    def test_integrated_scopes_and_receipt_validation(self):
        _, names = d.source._metadata()
        protocol = json.loads((DOCS / "training-allocation-verification.json").read_bytes())
        public = json.loads((DOCS / "hospital-client-verification.json").read_bytes())
        clock = dict(wall_seconds=1, cpu_seconds=1)
        first = dict(authentication=clock, total=clock, peak_bytes=1, protocol=protocol, studies={})
        second = dict(authentication=clock, total=clock, peak_working_set_bytes=1,
                      aggregate_match=True, aligned=True, conserved=True, studies={})
        expected = dict(records=60, groups=30, negative=30, positive=30)
        manifest = dict(studies={})
        visited = set()
        previous = None

        def visit(client, scope):
            nonlocal previous
            if previous is not None:
                old, handle = previous
                self.assertEqual(old.state, "closed")
                with self.assertRaises(PermissionError):
                    old.dataset(handle)
                with self.assertRaises(PermissionError):
                    client.dataset(handle)
            previous = client, scope
            visited.add((scope.feature, scope.site, scope.scenario))
            self.assertEqual(set(client.metadata()),
                             {"site", "state", "scenario", "task", "feature", "revision"})
            x, y = client.dataset(scope)
            self.assertFalse(x.flags.writeable or y.flags.writeable)
            self.assertEqual(len(y), scope.count)

        for task, contexts in names.items():
            data = d._buffers(Synthetic(), task, expected)
            manifest["studies"][task] = dict(partitions=dict(training=expected))
            cases, checks = {}, {}
            for scenario in d.source.SCENARIOS:
                membership = d._membership(data[-1], scenario, None)
                rows = [dict(asdict(r), accepted=True, both_classes=True) for r in membership[1]]
                cases[scenario] = dict(sites=json.loads(json.dumps(rows, default=str)),
                                       allocation_and_replay=clock)
                verified = d._visit(task, scenario, data, membership, visit, "synthetic")
                checks[scenario] = dict(checks=clock, reconstruction=clock, verified=verified)
            first["studies"][task] = dict(extraction=clock, contexts=contexts, cases=cases)
            second["studies"][task] = dict(preparation=clock, scenarios=checks)
        self.assertEqual(len(visited), 30)
        self.assertEqual(previous[0].state, "closed")
        args = manifest, names, protocol, public
        self.assertEqual(reconcile(first, second, *args), (6, 30))
        for change in (dict(site="invalid"), dict(groups=1), dict(positive=0),
                       dict(share="0"), dict(accepted=False), dict(extra=[])):
            bad = deepcopy(first)
            bad["studies"]["heart"]["cases"]["iid-proxy"]["sites"][0].update(change)
            with self.assertRaises(ValueError):
                reconcile(bad, second, *args)
        for bad in ({}, None, dict(second, aligned=False), dict(second, studies={})):
            with self.assertRaises(ValueError):
                reconcile(first, bad, *args)
