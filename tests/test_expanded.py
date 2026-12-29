"""Generated rows, disposable stores and constructed states only."""
from collections import Counter
from contextlib import contextmanager
from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, time
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import test_preprocessing_integration as fixtures
from federated_learning import admission as a, local_training as local
from federated_learning.experiments import matrix as m, batch as b, preparation as prep
from federated_learning.experiments import accounting as acct, analysis, pilot
from federated_learning.hospital_client import HospitalClient
from federated_learning.model_registry import Registry, _stage, disk_observer
from federated_learning.model_artifacts import Lineage, initial_record, _canonical
from federated_learning.training_identity import Operation, derive_seed


def op(line, site, parent):
    return Operation(session=line.session, policy=line.policy, site=site, scenario=line.scenario,
                     round_number=1, parent_version=0, parent_sha256=parent.fingerprint)


@contextmanager
def disposable(name):
    with TemporaryDirectory() as tmp, patch.object(b, "BASE", Path(tmp)), patch.object(b.st, "_acl"):
        p = b.Batch(b._SEAL, name, m.plan(name), time()+1200, monotonic(), 0, 0)
        token = disk_observer.set(p.disk)
        try:
            p.write("plan", p.raw)
            p.state = "ready"
            p.write("index", p.status())
            yield p
        finally:
            disk_observer.reset(token)


class Expanded(TestCase):
    def test_plans_and_gate(self):
        self.assertEqual(m.digest(m.historical()), m.PILOT)
        for name in m.BATCHES:
            identity = m.digest(m.plan(name))
            self.assertEqual(m.verified(name, identity), m.plan(name))
            with self.assertRaises(PermissionError):
                m.verified(name, m.PILOT)
        with self.assertRaises(PermissionError):
            b._authorize(None, None)
        raw = _canonical(dict(stage="M11-04-C1", operator="Monish", plan="mock",
                              decision="approved", expires_utc=90))
        self.assertEqual(b.decision(raw, "C1", "mock", 1), 90)
        for label, plan, now in (("C2","mock",1),("C1","other",1),("C1","mock",90)):
            with self.assertRaises(PermissionError):
                b.decision(raw, label, plan, now)

    def test_payloads(self):
        for feature, size in (("heart-minimal-v1",524),("readmission-minimal-v1",670),
                              ("diabetes-expanded-v2",798)):
            for seed in (42,123,2026):
                line = Lineage("fixture", "iid-proxy", feature, seed)
                zero = initial_record(line)
                self.assertEqual(zero.artifact.state().config.seed, seed)
                self.assertEqual(len(zero.artifact.payload), size+len(str(seed))-2)
                print("canonical bytes", feature, seed, len(zero.artifact.payload))
                self.assertEqual(Lineage.decode(line.canonical()), line)
                if seed == 42:
                    old = initial_record(replace(line, expanded_seed=None))
                    self.assertEqual(old.artifact.payload, zero.artifact.payload)
                    self.assertNotEqual(old.lineage_id, zero.lineage_id)
            for bad in (True, 0, 42.0, 2027):
                with self.assertRaises(ValueError):
                    m.Policy.expanded(feature, bad)

    def test_paired_fit(self):
        # Exactly two optimizer calls on six numerical rows each.
        budget = local.Budget()
        outputs = []
        for seed in (None, 42):
            line = Lineage("fixture", "iid-proxy", "heart-minimal-v1", seed)
            parent = initial_record(line)
            operation = op(line, a.SITES[0], parent)
            client = HospitalClient(operation.site)
            try:
                x = np.arange(36, dtype=np.float32).reshape(6,6)/32
                y = np.array([0,1]*3, np.uint8)
                scope = client._prepare(line.scenario, parent.artifact.state().spec, 6, x, y,
                                        population="synthetic")
                result = local.train_local(client, scope, parent.artifact.payload, operation,
                                           trusted=operation, budget=budget, synthetic=True)
                outputs.append((result.update_sha256, derive_seed(operation,"order",0),
                                derive_seed(operation,"estimator",0)))
            finally:
                client.close()
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual((budget.attempts,budget.completed,budget.visits),(2,2,12))

    def test_successor_and_substitution(self):
        line = Lineage("fixture", "iid-proxy", "heart-minimal-v1", 123)
        parent = initial_record(line)
        rows, roster = [], []
        for i, site in enumerate(a.SITES, 1):
            operation = op(line, site, parent)
            roster.append(a.Expected(operation, i))
            state = parent.artifact.state()
            w, bias = state.extract()
            state = local.State(state.spec,state.config,w+i,bias+i)
            result = local.Result(operation,state,local.wire.fingerprint(state),i,0.)
            rows.append(a.Contribution(result,"completed","full",1,i))
        ctx = a.Context(tuple(roster),False,3)
        candidate = pilot.aggregation.aggregate(ctx, rows)
        self.assertTrue(pilot.verify_candidate(candidate,ctx,rows))
        manifest = pilot.build_manifest(candidate,ctx,rows,lineage=line)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = Registry(root,line)
            store.initialize(parent)
            for other in (replace(line,expanded_seed=2026), replace(line,expanded_seed=None),
                          replace(line,feature="diabetes-expanded-v2")):
                foreign = op(other, a.SITES[0], parent)
                with self.assertRaises(ValueError):
                    store.distribute(foreign,trusted=foreign)
                with self.assertRaises(ValueError):
                    Registry(root,other).recover()
                wrong = replace(rows[0],result=replace(rows[0].result,operation=foreign))
                with self.assertRaises(ValueError):
                    a.admit(ctx,[wrong]+rows[1:])
            valid = roster[0].operation
            self.assertEqual(local.wire.dumps(store.distribute(valid,trusted=valid)),parent.artifact.payload)
            accepted = store.publish("round-1",candidate,ctx,rows,manifest=manifest)
            self.assertEqual(Registry(root,line).recover()[-1],accepted)
            np.testing.assert_allclose(accepted.artifact.state().extract()[0],14/6)

    def test_all_reservations(self):
        totals = Counter()
        for name in m.BATCHES:
            with disposable(name) as p:
                n, v, *_ = m.SIZES[p.task]
                counts = {s:(n//3,n//3,n-2*(n//3)) for s in m.SCENARIOS}
                for seed in p.seeds:
                    access = p.begin(seed)
                    book = acct.Journal(access,counts)
                    with self.assertRaises(PermissionError):
                        p.begin(seed)
                    for step in book.steps:
                        self.assertEqual(seed,step.seed)
                        with book.reserve(step) as ticket:
                            ticket.claim(step.action,(step.arm,))
                            if step.action == "publish":
                                for action in acct.NESTED:
                                    ticket.charge(action)
                                    ticket.done()
                        totals.update(step.cost())
                        if step.action == "score":
                            totals["predictions"] += v
                    totals.update(slots=book.index,nested=book.completed_nested)
                    doc = json.loads((access.root/"ledger").read_bytes())
                    self.assertEqual((doc["attempted"],doc["completed"]),(60,60))
                    self.assertFalse(any(doc["remaining"].values()))
                    with self.assertRaises(PermissionError), book.reserve(book.steps[0]):
                        self.fail()
                    access.save("results",_canonical(dict(completed=60)))
                    p.finish(book)
                p.check("complete")
                self.assertEqual(p.disk.current,b.st._size(p.root))
        self.assertEqual(totals,Counter(local=144,central=24,federated=144,fits=312,visits=10926945,
            primary=48,reconstructions=144,aggregates=192,zero=16,successors=48,local_scores=48,
            central_scores=8,federated_scores=48,evaluations=104,predictions=1894022,slots=480,nested=192))

    def test_failure_and_storage(self):
        with disposable("C1") as p:
            path = _stage(p.root,b"mock")
            size = p.disk.current
            p.disk.remove_stage(path)
            self.assertEqual(p.disk.current,size-4)
            self.assertGreaterEqual(p.disk.peak,size)
            with self.assertRaises(PermissionError):
                p.disk(p.root,"reserve",16385)
            with self.assertRaises(PermissionError):
                p.begin(2026)
            access = p.begin(123)
            book = acct.Journal(access,{s:(72,72,72) for s in m.SCENARIOS})
            with self.assertRaises(InterruptedError), book.reserve(book.steps[0]):
                raise InterruptedError
            doc = json.loads((access.root/"ledger").read_bytes())
            self.assertEqual((doc["state"],doc["attempted"],doc["completed"]),("failed",1,0))
            with self.assertRaises(PermissionError), book.reserve(book.steps[1]):
                self.fail()
            with self.assertRaises(PermissionError):
                p.begin(2026)
            with self.assertRaises(FileExistsError):
                b.Batch(b._SEAL,"C1",p.raw,p.expiry,p.start,0,0)

    def test_statistics(self):
        d = analysis.paired({s:(0.5,[0.25,0.5,0.75],[0.25,0.5,v])
                             for s,v in zip((42,123,2026),(0.25,0.5,0.75))})["statistics"]
        self.assertEqual(d["final"]["sd"],0.25)
        self.assertEqual(d["versus_pool"]["mean"],0)
        self.assertEqual(d["change31"]["maximum"],0.5)
        self.assertEqual(d["versus_local"]["minimum"],-0.25)
        self.assertIsNone(analysis.summary([None])["mean"])

    def test_windows_guard(self):
        from federated_learning.experiments.supervisor import _supervise, launch
        with self.assertRaises(PermissionError):
            launch()
        code = ("import time,subprocess; subprocess.Popen(['powershell.exe','-NoProfile',"
                "'-Command','Start-Sleep 10']); time.sleep(10)")
        timeout = _supervise(code,3,2**30)
        memory = _supervise(code,6,1024)
        print("supervisor",timeout,memory)
        self.assertEqual(timeout["reason"],"timeout")
        self.assertGreaterEqual(timeout["processes"],2)
        self.assertEqual(memory["reason"],"memory")

    def test_preparation_counts(self):
        from types import SimpleNamespace
        f = fixtures.SyntheticWorkflow()
        self.addCleanup(f.doCleanups)
        f.setUp()
        frozen = json.loads(f.freeze_path.read_bytes())
        totals = Counter()

        def membership(groups, scenario, prior):
            self.assertEqual([(g.negative,g.positive) for g in groups],[(1,1)]*5)
            return np.array([0,1,2,0,1]), tuple(
                SimpleNamespace(site=site, observations=n, positive=n//2)
                for site,n in zip(a.SITES,(4,4,2)))

        history = f.root/"simulation/m07"
        history.mkdir(parents=True)
        for name, (task, seeds) in m.BATCHES.items():
            fake = object.__new__(b.Batch)
            fake.check = lambda state: self.assertEqual(state,"preparing")
            fake.task = task
            context = prep.Context(fake)
            contexts = {task:["fixture"]}
            cases = {s:dict(sites=[{}, {}, {}]) for s in m.SCENARIOS}
            (history/"task03.json").write_bytes(_canonical(dict(protocol={},studies={
                task:dict(contexts=contexts[task],cases=cases)})))
            module = prep.scoped._MODULES[task]
            with (patch.dict(m.SIZES,{task:(10,2,2,5)}),
                  patch.object(prep,"DATA",f.root),
                  patch.object(prep.source,"_metadata",return_value=(frozen,contexts)),
                  patch.object(prep.source,"public_status",return_value={}),
                  patch.object(prep.scoped,"_membership",side_effect=membership),
                  patch.object(module,"transform",wraps=module.transform) as transform):
                counts = context.prepare()
                self.assertEqual(transform.call_count,12)
                self.assertTrue(all(c.args[0] is context.spec for c in transform.call_args_list))
                self.assertEqual(context._train[0].shape,(10,context.spec.dimension))
                self.assertEqual(context._validation[0].shape,(2,context.spec.dimension))
                self.assertFalse(context._validation[0].flags.writeable)
                for scenario in counts:
                    seen = set()
                    for site in a.SITES:
                        rows = set(context._ranges[scenario,site])
                        self.assertFalse(rows & seen)
                        self.assertEqual(rows,{i^1 for i in rows})
                        seen.update(rows)
                    self.assertEqual(seen,set(range(10)))
                with self.assertRaises(PermissionError):
                    context.prepare()
                with self.assertRaises(PermissionError):
                    context.score(None,None,partition="testing")
                with self.assertRaises(PermissionError):
                    prep.extract(None,None,None,"testing",{})
                totals.update(context.events)
                context.close()
                self.assertIsNone(context._ranges)
        self.assertEqual([totals[k] for k in ("replay","full","selected","training","validation",
                         "grouped","allocate","recheck","mapping","mapping_hash","history")],
                         [5,37,20,5,5,2,10,10,9,45,5])
        self.assertEqual([totals[k] for k in ("diabetes","heart","readmission")],[9,7,14])

    def test_actual_group_recheck(self):
        groups = tuple(prep.source.engine.Group(f"g{i}",1,1) for i in range(300))
        prior = dict(cases={s:dict(sites=json.loads(json.dumps(
            prep.source._scenario(groups,s),default=str))) for s in m.SCENARIOS})
        indices = np.tile(np.arange(300),2)
        labels = np.repeat([0,1],300)
        sites = prep.allocate(groups,indices,labels,prior)
        for rows in sites.values():
            self.assertEqual(set(rows),{(i+300)%600 for i in rows})
