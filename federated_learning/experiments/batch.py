"""Single-writer Windows batch. No approval generator, retry or resume path."""
from collections import Counter
import ctypes
import json
import os
import shutil
from time import monotonic, process_time, time

from threadpoolctl import threadpool_limits

from ..experiment_authorization import require
from ..local_training_config import Policy
from ..model_artifacts import _canonical
from ..model_registry import _read, _root, _stage, disk_observer
from . import storage as st
from .accounting import Journal
from .matrix import BATCHES, SIZES, PROJECT, digest, verified
from .pilot import _execute
from .preparation import Context

BASE = st.BASE / "expanded"
_SEAL = object()


def decision(data, batch, identity, now):
    obj = json.loads(data)
    expiry = obj["expires_utc"]
    require(type(expiry) is int and now < expiry <= now + 86400)
    require(data == _canonical(dict(operator="Monish", stage="M11-04-"+batch,
                                    plan=identity, decision="approved", expires_utc=expiry)))
    return expiry


class Disk:
    """Account logical bytes for staged writes, including simultaneous old and new files."""
    def __init__(self, root, baseline, overhead=0):
        self.root, self.baseline, self.overhead = root, baseline, overhead
        self.events = Counter()
        self.peak = self.current = 0
        self.pending = None
        self(root, "start")

    def __call__(self, path, event, extra=0):
        require(path.is_relative_to(self.root) and extra >= 0)
        _root(path)
        size = st._size(self.root)
        if event == "reserve":
            require(self.pending is None and size == self.current and 0 < extra <= 16384)
            self.pending = size + extra
        elif event == "create":
            require(size == self.pending)
            self.pending = None
        elif event in ("replace", "delete"):
            require(size <= self.current)
            self.events["released_bytes"] += self.current - size
        else:
            require(size == self.current)
        require(size + extra <= 10000000 and size + extra + self.overhead <= 2**20
                and self.baseline + size + extra <= 3000000000
                and shutil.disk_usage(path).free >= 2**30 + extra)
        self.current = size
        self.peak = max(self.peak, size)
        self.events[event] += 1

    def remove_stage(self, path):
        # Only for a caller-owned disposable staging file before publication.
        require(path.parent.is_relative_to(self.root) and path.name.startswith("stage-"))
        _root(path.parent)
        _read(path)
        path.unlink()
        self(path.parent, "delete")


class Batch:
    def __init__(self, seal, batch, raw, expiry, start, baseline, overhead):
        require(seal is _SEAL)
        self.seal, self.batch, self.raw = seal, batch, raw
        self.task, self.seeds = BATCHES[batch]
        self.identity, self.start, self.expiry = digest(raw), start, expiry
        self.root = BASE/batch
        self.root.mkdir(exist_ok=False)
        st._acl(self.root)
        self.disk = Disk(self.root, baseline, overhead)
        self.index, self.state = 0, "consumed"
        self.receipt = _canonical(dict(plan=self.identity, expires=expiry, consumed=True))
        self.disk(self.root, "reserve", len(self.receipt))
        with (self.root/"consumed").open("xb") as stream:
            stream.write(self.receipt)
            stream.flush()
            os.fsync(stream.fileno())
        self.disk(self.root, "create")
        st._acl(self.root/"consumed")

    def write(self, name, data, replace=False):
        path = self.root/name
        require(name in ("plan", "index", "preparation") and os.path.lexists(path) == replace)
        os.replace(_stage(self.root, data), path)
        self.disk(self.root, "replace" if replace else "install")
        require(_read(path) == data)

    def status(self):
        return _canonical(dict(plan=self.identity, completed=self.index, state=self.state,
                               attempted=self.index+int(self.state == "running")))

    def check(self, state):
        require(self.seal is _SEAL and self.state == state and time() < self.expiry
                and self.root == BASE/self.batch and disk_observer.get() is self.disk)
        _root(self.root)
        require(_read(self.root/"consumed") == self.receipt and
                _read(self.root/"plan") == self.raw and _read(self.root/"index") == self.status())
        require(monotonic()-self.start < 1800 and 0 < st._peak() < 2**30)
        self.disk(self.root, "check")

    def begin(self, seed):
        self.check("ready")
        require(self.index < len(self.seeds) and seed == self.seeds[self.index])
        self.state = "running"
        self.write("index", self.status(), True)
        return SeedAccess(self, seed)

    def finish(self, book):
        self.check("running")
        book.verify()
        require(book.access.parent is self and book.index == 60 and book.state == "complete"
                and book.completed_nested == book.nested == 24)
        require(json.loads(_read(book.access.root/"results"))["completed"] == 60)
        self.index += 1
        self.state = "complete" if self.index == len(self.seeds) else "ready"
        self.write("index", self.status(), True)


class SeedAccess(st.Access):
    def __init__(self, parent, seed):
        parent.check("running")
        require(seed == parent.seeds[parent.index])
        self.parent, self.seed, self.start = parent, seed, parent.start
        self.prefix = "m11-"+parent.batch.lower()+"-"+str(seed)+"-"
        self.sizes = SIZES[parent.task][:2]
        self.policy = Policy.expanded(json.loads(parent.raw)["profile"], seed)
        self.plan_id = digest(_canonical([parent.identity, self.policy.fingerprint]))
        self.root = parent.root/str(seed)
        self.root.mkdir(exist_ok=False)
        st._acl(self.root)

    def check(self, extra=0):
        p = self.parent
        p.check("running")
        require(self.seed == p.seeds[p.index] and self.root == p.root/str(self.seed)
                and self.policy == Policy.expanded(json.loads(p.raw)["profile"], self.seed)
                and p.disk.current + extra + p.disk.overhead <= 2**20)
        _root(self.root)


def _authorize(batch, confirmation):
    start = monotonic()
    raw = verified(batch, confirmation)
    # Only the supervised launcher provides this process-local marker.
    require(os.environ.get("M11_JOB") == confirmation and os.name == "nt")
    member = ctypes.c_int()
    require(ctypes.windll.kernel32.IsProcessInJob(ctypes.c_void_p(-1), None,
                                                 ctypes.byref(member)) and member.value)
    st._acl(st.BASE)
    st._acl(BASE)
    require(not os.path.lexists(BASE/batch))
    approval = BASE/(batch+".json")
    st._acl(approval)
    data = _read(approval)
    expiry = decision(data, batch, confirmation, time())
    qualification = json.loads(raw)["qualification"]
    if qualification:
        path = BASE/qualification/"index"
        st._acl(path)
        previous = json.loads(_read(path))
        require(previous["state"] == "complete" and previous["completed"] == 1)
        proof = BASE/(qualification+"-qualification.json")
        st._acl(proof)
        require(_read(proof) == _canonical(dict(operator="Monish", qualification=qualification,
                                                 plan=previous["plan"], engineering=True,
                                                 resources=True, next_plan=confirmation)))
        verified(qualification, previous["plan"])
    baseline = st._size(PROJECT)+st._size(st.DATA)
    st._limits(monotonic()-start, st._peak(), 0, 2**20, baseline, shutil.disk_usage(BASE).free)
    return Batch(_SEAL, batch, raw, expiry, start, baseline, len(data))


def _run(batch, confirmation):
    parent = _authorize(batch, confirmation)
    token = disk_observer.set(parent.disk)
    provider = Context(parent)
    try:
        parent.write("plan", parent.raw)
        parent.state = "preparing"
        parent.write("index", parent.status())
        with threadpool_limits(limits=1):
            start, cpu = monotonic(), process_time()
            counts = provider.prepare()
            parent.check("preparing")
            parent.write("preparation", _canonical(dict(events=provider.events,
                         seconds=monotonic()-start, cpu=process_time()-cpu)))
            parent.state = "ready"
            parent.write("index", parent.status(), True)
            for seed in parent.seeds:
                access = provider.access = parent.begin(seed)
                book = Journal(access, counts)
                start, cpu = monotonic(), process_time()
                result = _execute(provider, book, counts)
                result.update(seed=seed, plan=access.plan_id, seconds=monotonic()-start,
                              cpu=process_time()-cpu, checkpoint=parent.disk.peak)
                access.save("results", _canonical(result))
                verified(batch, confirmation)
                parent.finish(book)
                provider.access = None
        parent.check("complete")
        require(parent.disk.pending is None)
        for path in parent.root.rglob("*"):
            st._acl(path)
        parent.check("complete")
        return parent.disk.current, parent.disk.peak
    finally:
        provider.close()
        disk_observer.reset(token)
