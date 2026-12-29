"""Trusted local operator only. launch requires a separate private decision."""
from collections import Counter
import ctypes
import json
import os
import shutil
from time import time, monotonic, process_time

import numpy as np
from threadpoolctl import threadpool_limits
from federated_learning.experiments import supervisor
from federated_learning.experiments.preparation import source, scoped
from machine_learning.preprocessing.ingestion import observer, observe_access
from machine_learning.evaluation.binary_metrics import evaluate
from machine_learning.models.logistic import probabilities
from . import plans as p

st, require = p.st, p.require
_SEAL = object()


def decision(raw, batch, identity, now):
    end = json.loads(raw)["expires"]
    require(type(end) is int and now < end <= now+1800 and raw == p.encode(dict(
        operator="Monish", schema="m12-grant-v1", batch=batch, plan=identity,
        decision="approve-reserved-once", expires=end)))
    return end


class Book:
    def __init__(self, seal, plan, root, expiry, baseline):
        require(seal is _SEAL)
        self.plan, self.root, self.expiry = plan, root, expiry
        self.start, self.cpu, self.baseline = monotonic(), process_time(), baseline
        self.identity = p.digest(p.encode(plan))
        self.events = Counter()
        self.attempted = self.completed = 0
        self.phase = "consumed"
        self.check()
        root.mkdir(exist_ok=False)
        st._acl(root)
        self.record()

    def check(self):
        require(time() < self.expiry and monotonic()-self.start < 1800)
        require(self.identity == p.digest(p.encode(self.plan)))
        st._limits(monotonic()-self.start, st._peak(), 0, 2**20,
                   self.baseline, shutil.disk_usage(self.root.parent).free)

    def record(self, result=None):
        n = self.plan["population"]["records"]
        event = dict(plan=self.identity, phase=self.phase, attempted=self.attempted,
                     completed=self.completed, remaining=27-self.attempted,
                     visits=n*self.attempted, completed_visits=n*self.completed,
                     source=dict(self.events), result=result, peak=st._peak(),
                     elapsed=monotonic()-self.start, cpu=process_time()-self.cpu)
        data = p.encode(event)+b"\n"
        require(st._size(self.root)+len(data) <= 2**20)
        path = self.root / "journal"
        if os.path.lexists(path):
            require(path.is_file() and path.stat().st_nlink == 1
                    and not path.lstat().st_file_attributes & 1024)
        with path.open("ab") as stream:
            require(stream.write(data) == len(data))
            stream.flush()
            os.fsync(stream.fileno())

    def event(self, key):
        require(self.phase == "preparing" and self.events[key] < self.plan["access"].get(key, 0))
        self.events[key] += 1

    def reserve(self, index):
        self.check()
        require(self.phase == "ready" and self.completed == self.attempted == index < 27)
        self.attempted += 1
        self.phase = "reserved"
        self.record()


def _prepare(book):
    require(type(book) is Book and book.phase == "consumed")
    book.check()
    require(book is _active and book.root == p.ROOT / book.plan["batch"])
    book.phase = "preparing"
    book.record()
    plan = book.plan
    task = plan["task"]
    spec = source.CONTEXTS[task][0][0]
    require(spec.dimension == plan["width"] and p.STUDIES[plan["batch"]] == task)
    token = observer.set(book.event)
    try:
        session = source.boundaries.VerifiedPartitions(st.DATA)
        binding = session.binding(task)
        n = plan["population"]["records"]
        require(binding.assignment_sha256 == plan["assignment"] and binding.counts[2] == n
                and dict(binding.sources) == plan["sources"])
        x = np.empty((n, spec.dimension), np.float32)
        y = np.empty(n, np.uint8)
        rows = session.supervised(binding, "testing", spec.inputs)
        try:
            for i, (values, label) in enumerate(rows):
                require(i < n and type(label) is int and label in (0, 1))
                observe_access("transform")
                vector = scoped._MODULES[task].transform(spec, dict(zip(spec.inputs, values, strict=True)))
                require(vector.dtype == np.float32 and vector.shape == (spec.dimension,))
                x[i], y[i] = vector, label
        finally:
            rows.close()
        require(book.events == Counter(plan["access"]) and book.events["transform"] == n
                and int(y.sum()) == plan["population"]["positive"] and np.isfinite(x).all())
        x.flags.writeable = y.flags.writeable = False
        book.check()
        book.phase = "ready"
        book.record()
        return x, y
    finally:
        observer.reset(token)


def _score(state, x, y):
    return evaluate(y, probabilities(state.spec, state, x)[:, 1], .5)


def _execute(book):
    require(type(book) is Book and book.phase == "consumed")
    plan = book.plan
    x = y = None
    try:
        x, y = _prepare(book)
        for i, row in enumerate(plan["models"]):
            state = p.load(plan, i, row, p.artifact(row))
            book.reserve(i)
            scores = _score(state, x, y)
            require(sum(map(sum, scores["confusion"])) == len(y))
            result = dict(schema="m12-aggregate-v1", disease=plan["task"], arm=row["arm"],
                          scenario=row["scenario"], scope=row["scope"], seed=row["seed"],
                          version=row["version"], population="M02-05.1/testing/0", samples=len(y),
                          provenance=book.identity, ordinal=i, definition=plan["metrics"],
                          units={"metrics":"fraction", "confusion":"count", "predicted_counts":"count"},
                          available={k:v is not None for k,v in scores["metrics"].items()},
                          limitations="internal, shared split, descriptive only", **scores)
            book.check()
            book.completed += 1
            book.phase = "ready"
            book.record(result)
        book.check()
        require(book.completed == plan["evaluations"] == 27 and len(y)*27 == plan["visits"])
        book.phase = "complete"
        book.record()
    except BaseException:
        book.phase = "failed"
        book.record()
        raise
    finally:
        x = y = None


_active = None


def _run(batch, confirmation):
    global _active
    require(_active is None)
    member = ctypes.c_int()
    require(os.name == "nt" and os.environ.get("M11_JOB") == confirmation
            and ctypes.windll.kernel32.IsProcessInJob(ctypes.c_void_p(-1), None,
                                                     ctypes.byref(member)) and member.value)
    st._acl(p.ROOT.parent)
    st._acl(p.ROOT)
    plan = p.verified(batch, confirmation)
    expiry = decision(p.private(p.ROOT / (batch+".approval")), batch, confirmation, time())
    baseline = st._size(st.PROJECT)+st._size(st.DATA)
    with threadpool_limits(limits=1):
        book = Book(_SEAL, plan, p.ROOT / batch, expiry, baseline)
        _active = book
        try:
            _execute(book)
        finally:
            _active = None


def launch(batch, confirmation):
    require(batch in p.STUDIES and type(confirmation) is str)
    p.verified(batch, confirmation)
    code = ("from model_evaluation.runner import _run\n"
            "try:\n _run(%r, %r)\nexcept BaseException:\n raise SystemExit(1) from None"
            % (batch, confirmation))
    return supervisor._supervise(code, 1800, 2**30, confirmation)
