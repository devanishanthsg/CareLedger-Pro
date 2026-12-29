"""Generated fixtures only. Never provision an approval or open genuine sources."""
from collections import Counter
from dataclasses import asdict
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import time
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import test_preprocessing_integration as fixtures
from machine_learning.models.state import State
from model_evaluation import runner as r

p = r.p


def fixture(batch="E1", n=2):
    task = p.STUDIES[batch]
    profile = {"heart":"heart-minimal-v1", "diabetes":"diabetes-expanded-v2",
               "readmission":"readmission-minimal-v1"}[task]
    models, payloads = [], {}
    for seed, arm, scenario, scope in p.roles():
        pilot = task == "heart" and seed == 42
        policy = p.m.Policy.reference(profile) if pilot else p.m.Policy.expanded(profile, seed)
        spec, cfg = p.m.carrier(policy)
        raw = p.wire.dumps(State.zero(spec, cfg))
        payloads[seed] = raw
        models.append(dict(task=task, profile=profile, config=asdict(cfg), assignment="fixture",
                           implementation=p.m.REV if pilot else "1ded658ec41e7df064a2b34e29b346fe35b8894c",
                           policy=policy.fingerprint, version=3, passes=3, threshold=.5,
                           seed=seed, arm=arm, scenario=scenario, scope=scope, sha256=p.digest(raw)))
    return dict(task=task, batch=batch, profile=profile, models=models, assignment="fixture",
                population=dict(records=n, positive=n//2), access=p.access(task,n),
                width=spec.dimension, evaluations=27, visits=n*27, metrics="fixture"), payloads


class Evaluation(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(p,"ROOT",self.root))
        self.enterContext(patch.object(r.st,"_acl"))
        self.plan, self.raw = fixture()
        self.enterContext(patch.object(p,"artifact",side_effect=lambda row:self.raw[row["seed"]]))

    def book(self):
        return r.Book(r._SEAL,self.plan,self.root/self.plan["batch"],time()+300,0)

    def test_denied(self):
        with self.assertRaises(PermissionError):
            r._prepare(None)
        with self.assertRaises(PermissionError):
            r._prepare(self.book())
        with self.assertRaises(PermissionError):
            r.Book(None,self.plan,self.root/"invalid",time()+300,0)

    def test_grant_binding(self):
        grant = dict(operator="Monish",schema="m12-grant-v1",batch="E1",plan="mock",
                     decision="approve-reserved-once",expires=110)
        data = p.encode(grant)
        self.assertEqual(r.decision(data,"E1","mock",100),110)
        for args in [("E2","mock",100),("E1","wrong",100),("E1","mock",110)]:
            with self.assertRaises(PermissionError):
                r.decision(data,*args)

    def test_identity(self):
        row = self.plan["models"][0]
        for k,v in dict(task="diabetes",profile="wrong",seed=123,arm="local",scenario="bad",
                        scope="bad",assignment="other",version=2).items():
            with self.assertRaises(PermissionError):
                p.load(self.plan,0,dict(row,**{k:v}),self.raw[42])
        with self.assertRaises(PermissionError):
            p.load(self.plan,0,row,self.raw[123])
        with self.assertRaises(PermissionError):
            p.load(self.plan,0,row,self.raw[42]+b"x")

    def test_nonfinite(self):
        obj = json.loads(self.raw[42])
        obj["intercept"] = ["7ff0000000000000"]
        raw = p.encode(obj)
        row = self.plan["models"][0]
        row["sha256"] = p.digest(raw)
        with self.assertRaises(ValueError):
            p.load(self.plan,0,row,raw)

    def test_probability_and_threshold(self):
        state = p.load(self.plan,0,self.plan["models"][0],self.raw[42])
        x = np.zeros((3,6),np.float32)
        x[:,0] = [-1,0,1]
        w,b = state.extract()
        w[0,0] = 1000
        state = State(state.spec,state.config,w,b)
        self.assertEqual(r.probabilities(state.spec,state,x)[:,1].tolist(),[0,.5,1])
        self.assertEqual(r._score(state,x,np.array([0,1,1]))["confusion"],[[1,0],[0,2]])

    def test_missing_and_pr(self):
        result = r.evaluate([0,1],[.3,.1])
        self.assertEqual(result["undefined"]["precision"],"no predicted positives")
        self.assertIsNone(result["metrics"]["precision"])
        self.assertEqual(result["metrics"]["recall"],0)
        self.assertNotEqual(result["metrics"]["average_precision"],result["metrics"]["trapezoidal_pr_auc"])
        self.assertIsNone(r.evaluate([0,0],[.1,.2])["metrics"]["roc_auc"])

    def test_access(self):
        f = fixtures.SyntheticWorkflow()
        self.addCleanup(f.doCleanups)
        f.setUp()
        frozen = json.loads(f.freeze_path.read_bytes())
        for batch,task in p.STUDIES.items():
            self.plan,_ = fixture(batch)
            a = frozen["studies"][task]["assignment_sha256"]
            self.plan.update(sources=frozen["source_sha256"],assignment=a)
            book = self.book()
            with patch.object(r.st,"DATA",f.root), patch.object(r,"_active",book):
                x,y = r._prepare(book)
                self.assertEqual(x.shape,(2,self.plan["width"]))
                self.assertEqual(book.events,Counter(self.plan["access"]))
                with self.assertRaises(PermissionError):
                    r._prepare(book)

    def test_wrong_population(self):
        f = fixtures.SyntheticWorkflow()
        self.addCleanup(f.doCleanups)
        f.setUp()
        book = self.book()
        with patch.object(r.st,"DATA",f.root), patch.object(r,"_active",book):
            with self.assertRaises(PermissionError):
                r._prepare(book)
        self.assertEqual(book.events["testing"],0)

    def test_source_overrun(self):
        book = self.book()
        book.phase = "preparing"
        book.event("testing")
        for k in ["testing","training","validation","unknown"]:
            with self.assertRaises(PermissionError):
                book.event(k)

    def test_interrupt(self):
        book = self.book()
        book.phase = "ready"
        book.reserve(0)
        self.assertEqual(json.loads((book.root/"journal").read_bytes().splitlines()[-1])["phase"],"reserved")
        with self.assertRaises(FileExistsError):
            self.book()
        with self.assertRaises(PermissionError):
            book.reserve(0)

    @staticmethod
    def arrays(book):
        book.phase = "ready"
        n = book.plan["population"]["records"]
        return np.zeros((n,book.plan["width"]),np.float32),np.arange(n)%2

    def test_failure(self):
        book = self.book()
        with patch.object(r,"_prepare",self.arrays), patch.object(r,"probabilities",side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                r._execute(book)
        self.assertEqual((book.phase,book.attempted,book.completed),("failed",1,0))
        with self.assertRaises(FileExistsError):
            self.book()

    def test_schedule(self):
        visits = 0
        for batch,task in p.STUDIES.items():
            n = p.m.SIZES[task][2]
            self.plan,self.raw = fixture(batch,n)
            book = self.book()
            with patch.object(r,"_prepare",self.arrays), patch.object(r,"probabilities",wraps=r.probabilities) as calls:
                r._execute(book)
                self.assertEqual(calls.call_count,27)
                visits += sum(len(c.args[2]) for c in calls.call_args_list)
            self.assertEqual((book.phase,book.completed),("complete",27))
            with self.assertRaises(PermissionError):
                r._execute(book)
            raw = (book.root/"journal").read_bytes()
            self.assertLess(len(raw),2**20)
            for forbidden in (b"probabilities",b"patient",b"coef",b"intercept",b"predictions",b"membership"):
                self.assertNotIn(forbidden,raw)
            self.assertEqual(sum(bool(json.loads(z)["result"]) for z in raw.splitlines()),27)
        self.assertEqual(visits,1311714)

    def test_supervisor(self):
        with patch.object(p,"verified"), patch.object(r.supervisor,"_supervise") as supervise:
            r.launch("E1","mock")
            self.assertEqual(supervise.call_args.args[1:],(1800,2**30,"mock"))
        with self.assertRaises(PermissionError):
            r.st._limits(1800,10,0,0,0,2**31)
        with self.assertRaises(PermissionError):
            r.st._limits(1,2**30,0,0,0,2**31)

    def test_historical(self):
        self.assertEqual(p.digest(p.m.sources()),"a04254ac43abf4fbca710b730cfd1035e0876300b3268821efbd283c3b89e627")
        self.assertEqual(p.digest(p.m.historical()),p.m.PILOT)
