"""Exercise real control flow with synthetic inputs and mocked source boundaries."""
from contextlib import ExitStack
from dataclasses import replace
from hashlib import sha256
import json
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from machine_learning.preprocessing import boundaries as b, partitioning as part, validation as v
from federated_learning.experiments import provider as p, pilot, accounting
from federated_learning.model_artifacts import initial_record, Lineage
from federated_learning.local_training_config import Policy
if __package__:
    from .test_pilot_controls import fixture, counts
else:
    from test_pilot_controls import fixture, counts


class Providers(TestCase):
    def test_mock_traversal(self):
        access = fixture(self)
        frozen = json.loads(part.FROZEN.read_bytes())
        fake = {}
        for name, study in frozen["studies"].items():
            tags = bytes(study["excluded"]) + b"".join(
                bytes([i])*study["partitions"][k]["records"] for i,k in enumerate(b.PARTS, 1))
            fake[name] = tags
            study["assignment_sha256"] = sha256(tags).hexdigest()
        root = access.root
        f = root / "mock.json"
        f.write_text(json.dumps(frozen), encoding="utf8")
        evidence = json.loads(part.FROZEN.with_name("eligibility-summary.json").read_bytes())
        (root / "eligibility-summary.json").write_text(json.dumps(evidence), encoding="utf8")
        prior = root / "simulation/m07"
        prior.mkdir(parents=True)
        (prior / "task03.json").write_text(json.dumps(dict(protocol={}, studies=dict(
            heart=dict(contexts=[p.PROFILE])))), encoding="utf8")
        calls, scans = [], []

        def fingerprint(paths):
            calls.append(len(paths))
            return {k:frozen["source_sha256"][k] for k in paths}

        def population(name, rows):
            cohort = evidence["cohorts"][name]
            return SimpleNamespace(source_size=cohort["source"], name=name,
                                   labels=[0]*cohort["binary"]["0"]+[1]*cohort["binary"]["1"])

        def rows(path, schema, lookup=None):
            scans.append(schema.name)
            return ()

        def heart_rows(path, schema, lookup=None):
            scans.append(schema.name)
            for i in range(303):
                fields = dict(age=str(i+1), cp="1", trestbps="100",
                              num=str(int(i < 99 or 216 <= i < 236)))
                yield tuple(fields.get(k, "1") for k in schema.fields)

        with ExitStack() as stack:
            def mock(obj, name, **kwargs):
                return stack.enter_context(patch.object(obj, name, **kwargs))

            mock(p, "DATA", new=root)
            mock(part, "FROZEN", new=f)
            mock(b, "PINNED", new={k:sha256(t).hexdigest() for k,t in fake.items()})
            for module in (part, b, v):
                mock(module, "fingerprints", side_effect=fingerprint)
            mock(part, "mappings", return_value={part.eligibility.DISPOSITION: {}})
            mock(part.eligibility, "check_mapping")
            mock(part, "validated_rows", side_effect=rows)
            mock(part, "collect", side_effect=population)
            mock(part, "assign")
            mock(part, "reconcile", side_effect=lambda pop, _: ({}, fake[pop.name]))
            mock(part, "patient_check")
            mock(part, "verify_manifest")
            replay = mock(part, "replay", wraps=part.replay)
            mock(v, "validated_rows", side_effect=heart_rows)
            mock(p.source, "_metadata", return_value=(frozen, {"heart":[p.PROFILE]}))
            mock(p.source, "public_status", return_value={})
            mock(p, "_allocation", return_value={(s,h): () for s in p.source.SCENARIOS for h in p.SITES})
            transform = mock(p.heart, "transform", wraps=p.heart.transform)
            provider = p.HeartProvider(access)
            provider.prepare()
            self.assertEqual(replay.call_count, 1)
            self.assertEqual((calls.count(4), calls.count(1), len(calls)), (7, 4, 11))
            self.assertEqual([scans.count(s) for s in ("diabetes","heart","readmission")], [1,3,2])
            self.assertEqual(transform.call_count, 259)
            self.assertTrue(all(call.args[0] is p.heart.MINIMAL for call in transform.call_args_list))
            with self.assertRaises(PermissionError):
                provider.prepare()
            provider.close()
            self.assertIsNone(provider._validation)

    def test_allocation_rechecks(self):
        labels = np.tile([0, 1], 300)
        groups = tuple(p.source.engine.Group(f"g{i}", 1-int(y), int(y)) for i,y in enumerate(labels))
        history = dict(cases={s:dict(sites=json.loads(json.dumps(p.source._scenario(groups,s), default=str)))
                              for s in p.source.SCENARIOS})
        engine = p.source.engine
        with patch.object(engine, "allocate", wraps=engine.allocate) as allocate, patch.object(
                engine, "authenticate", wraps=engine.authenticate) as verify:
            result = p._allocation(labels, history)
            self.assertEqual((allocate.call_count, verify.call_count), (4, 2))
        for s in p.source.SCENARIOS:
            self.assertEqual(sorted(i for h in p.SITES for i in result[s,h]), list(range(600)))
        history["cases"]["quantity-skew"]["sites"] = []
        with self.assertRaises(PermissionError):
            p._allocation(labels, history)

    def setUp(self):
        access = fixture(self)
        self.provider = p.HeartProvider(access)
        self.addCleanup(self.provider.close)
        self.provider.started = True
        self.provider._train = (np.zeros((216,6), np.float32), np.arange(216,dtype=np.uint8)%2)
        self.provider._validation = (np.ones((43,6), np.float32), np.arange(43,dtype=np.uint8)%2)
        self.provider._ranges = {("iid-proxy","sim-a"): np.arange(71)}
        self.zero = initial_record(Lineage("mock", "iid-proxy", p.PROFILE)).artifact
        self.book = accounting.Journal(access, counts())

    def advance(self, n):
        for s in self.book.steps[:n]:
            with self.book.reserve(s) as ticket:
                ticket.claim(s.action, (s.arm,))

    def test_reuse_and_isolation(self):
        before = pilot._reuse(self.provider, self.zero)
        self.provider._train[0][1,0] = 1
        self.assertNotEqual(before, pilot._reuse(self.provider, self.zero))
        with self.assertRaises(PermissionError):
            p._extract(None, None, "testing")
        with self.assertRaises(PermissionError):
            self.provider.score(None, None, partition="testing")
        self.advance(3)
        with self.book.reserve(self.book.steps[3]) as ticket:
            score = self.provider.score(ticket, self.zero.state())
            self.assertEqual(sum(score["predicted_counts"]), 43)

    def test_local_capability(self):
        self.advance(4)
        step = self.book.steps[4]
        with self.book.reserve(step) as ticket:
            op = p._operation(step, self.zero.payload)
            client = p.HospitalClient(step.site)
            self.addCleanup(client.close)
            x,y = self.provider._train
            scope = client._prepare(step.scenario, p.heart.MINIMAL, 71, x[:71], y[:71],
                                    population="verified-training")
            permit = p.PilotPermit(ticket, client, scope, op)
            for change in (dict(site="sim-b"),dict(round_number=2),dict(session="other")):
                with self.assertRaises(PermissionError):
                    permit.authorize(client, scope, replace(op, **change))
            permit._reserve(op, 71)
            with self.assertRaises(PermissionError):
                permit._reserve(op, 71)

    def test_one_mock_publication(self):
        index = next(i for i,s in enumerate(self.book.steps) if s.action == "publish")
        self.advance(index)
        step = self.book.steps[index]
        root = self.book.access.root / "mock-registry"
        root.mkdir()
        line = Lineage("m11-federated-" + step.scenario, step.scenario, p.PROFILE)
        store = pilot.Registry(root, line)
        zero = store.initialize(initial_record(line))
        data = zero.artifact.payload
        sizes = counts()[step.scenario]
        results = [p.local_training.Result(p._operation(replace(step, site=site), data),
                                           zero.artifact.state(), zero.fingerprint, n, 0.)
                   for site,n in zip(p.SITES, sizes, strict=True)]
        with self.book.reserve(step) as ticket:
            first = pilot._publish(ticket, store, zero, results, sizes)
        self.assertEqual(self.book.nested, 4)
        self.assertEqual(store.recover(), (zero, first))
        self.assertEqual(len(list(root.glob("model-*"))), 1)

    def test_central_scope_and_failure_cleanup(self):
        self.advance(4)
        with self.assertRaises(PermissionError), self.book.reserve(self.book.steps[4]) as ticket:
            self.provider.central(ticket, self.zero.state())
        with patch.object(pilot, "authorize", return_value=self.provider.access), patch.object(
                pilot, "HeartProvider", return_value=self.provider), patch.object(
                self.provider, "prepare", side_effect=InterruptedError), self.assertRaises(InterruptedError):
            pilot.run()
        self.assertTrue(self.provider.closed)
        self.assertIsNone(self.provider._train)

    def test_cancel_closes_client(self):
        self.advance(4)
        client = p.HospitalClient("sim-a")
        with patch.object(p, "HospitalClient", return_value=client), patch.object(
                p.local_training.SGDClassifier, "fit", side_effect=InterruptedError) as fit:
            with self.assertRaises(RuntimeError), self.book.reserve(self.book.steps[4]) as ticket:
                self.provider.hospital(ticket, self.zero.payload)
            self.assertEqual(fit.call_count, 1)
            self.assertEqual(fit.call_args.args[0].shape, (71,6))
        self.assertEqual(client.state, "closed")
        self.assertEqual(self.book.state, "failed")
