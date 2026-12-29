"""Explicit one-shot entry point for the approved synthetic engineering run only."""
from collections import Counter
import ctypes
import inspect
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from time import monotonic, process_time
from unittest.mock import patch

from .comparative_runner import _run, SGDClassifier, evaluate, aggregation, verify_candidate
from federated_learning import model_registry as registry, experiment_budget as budget
from federated_learning.experiment_authorization import Plan, _issue, require

APPROVED = "310413992656dba35b12bbade1a2073881a6bf0cae7e8070629dbf8c266e7315"
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/m11/synthetic-integration-results.json"


def _peak():
    if os.name == "nt":
        buf = (ctypes.c_size_t * 10)()
        require(ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), buf,
                                                       ctypes.sizeof(buf)))
        return buf[8 // ctypes.sizeof(ctypes.c_size_t)]
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


class Monitor:
    def __init__(self, root):
        self.root = root
        self.start, self.cpu = monotonic(), process_time()
        self.storage = 0
        self.times, self.calls = Counter(), Counter()
        self.fit = inspect.unwrap(SGDClassifier.fit).__code__
        self.stage = registry._stage

    def profile(self, frame, event, arg):
        if event != "call":
            return
        code = frame.f_code
        if code is self.fit:
            self.calls["fits"] += 1
            self.calls["visits"] += len(frame.f_locals["X"])
        elif code is aggregation.aggregate.__code__:
            nested = frame.f_back.f_code is verify_candidate.__code__
            self.calls["reconstructions" if nested else "primary"] += 1
        elif code is evaluate.__code__:
            self.calls["evaluations"] += 1
        elif code is registry._commit.__code__:
            self.calls["successors" if frame.f_locals["old"] else "zero"] += 1

    def check(self):
        require(monotonic() - self.start < 900 and _peak() < 2**30)
        require(shutil.disk_usage(self.root).free > 2**30 + 10000000)

    def staged(self, root, data):
        path = self.stage(root, data)
        self.storage = max(self.storage, sum(f.stat().st_size for f in self.root.rglob("*")
                                             if f.is_file()))
        require(self.storage < 10000000)
        return path

    def record(self, phase, elapsed):
        self.times[phase] += elapsed
        self.check()


def _consume(marker):
    with marker.open("xb") as receipt:
        receipt.write(APPROVED.encode("ascii"))
        receipt.flush()
        os.fsync(receipt.fileno())


def main():
    plan = Plan()
    require(plan.fingerprint == APPROVED and not OUTPUT.exists() and sys.getprofile() is None)
    base = ROOT / ".local"
    base.mkdir(exist_ok=True)
    registry._root(base)
    _consume(base / "m11-task02.spent")
    with TemporaryDirectory(dir=base, prefix="m11-") as folder:
        root = Path(folder)
        monitor = Monitor(root)
        monitor.check()
        with patch.object(registry, "_stage", monitor.staged), patch.object(budget, "_stage", monitor.staged):
            ledger = budget.Ledger(root, plan, _issue(plan, APPROVED), create=True)
            sys.setprofile(monitor.profile)
            try:
                report = _run(ledger, monitor)
            finally:
                sys.setprofile(None)
        require(monitor.calls == Counter(fits=39, visits=900, evaluations=13, zero=2,
                                         successors=6, primary=6, reconstructions=18))
        monitor.check()
        report.update(scope="Synthetic engineering only. No clinical results.", plan=APPROVED,
                      measured=monitor.calls, phase_seconds=monitor.times,
                      elapsed_seconds=monotonic()-monitor.start, cpu_seconds=process_time()-monitor.cpu,
                      peak_working_set_bytes=_peak(), peak_staged_bytes=monitor.storage,
                      ledger=ledger.snapshot())
        with OUTPUT.open("x", encoding="ascii", newline="\n") as out:
            json.dump(report, out, allow_nan=False, sort_keys=True, indent=2)
            out.write("\n")


if __name__ == "__main__":
    main()
