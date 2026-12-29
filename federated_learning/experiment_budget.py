"""Single-process prefix ledger. Any incomplete attempt blocks continuation."""
from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
from threading import Lock

from .experiment_authorization import LIMITS, STEPS, Step, check, require
from .model_artifacts import _canonical
from .model_registry import _read, _root, _stage

_LOCK = Lock()


class Reservation:
    def __init__(self, ledger, step):
        self.ledger, self.step = ledger, step
        self.used = False

    def claim(self, action, arms):
        with _LOCK:
            check(self.ledger.plan, self.ledger.grant)
            require(self.ledger.active is self and not self.used and
                    self.step.action == action and self.step.arm in arms)
            self.used = True
            return self.step


class Ledger:
    def __init__(self, root, plan, grant, *, create=False):
        check(plan, grant)
        self.plan, self.grant = plan, grant
        self.root = Path(root)
        self.path = self.root / "budget"
        self.active = None
        with _LOCK:
            _root(self.root)
            if create:
                require(not any(self.root.iterdir()))
                self._write(0, "ready")
            self._load()

    def _document(self, count, status):
        require(type(count) is int and 0 <= count <= len(STEPS))
        require(status in (("ready",) if count == 0 else ("completed", "reserved", "failed")))
        remaining = Counter(LIMITS)
        for step in STEPS[:count]:
            remaining.subtract(step.cost())
        require(min(remaining.values()) >= 0)
        body = dict(schema="m11-account-v1", plan=self.plan.fingerprint, count=count,
                    status=status, remaining=dict(remaining))
        return dict(body, checksum=sha256(_canonical(body)).hexdigest())

    def _load(self):
        _root(self.root)
        raw = _read(self.path)
        doc = json.loads(raw)
        require(_canonical(self._document(doc["count"], doc["status"])) == raw)
        return doc

    def _write(self, count, status):
        raw = _canonical(self._document(count, status))
        os.replace(_stage(self.root, raw), self.path)
        require(_read(self.path) == raw)

    def snapshot(self):
        with _LOCK:
            return self._load()

    @contextmanager
    def reserve(self, step):
        with _LOCK:
            check(self.plan, self.grant)
            doc = self._load()
            i = doc["count"]
            require(doc["status"] in ("ready", "completed") and i < len(STEPS)
                    and type(step) is Step and step is STEPS[i])
            self._write(i + 1, "reserved")
            token = self.active = Reservation(self, step)
        status = "failed"
        try:
            yield token
            require(token.used)
            check(self.plan, self.grant)
            status = "completed"
        finally:
            with _LOCK:
                self.active = None
                current = self._load()
                require(current["count"] == i + 1 and current["status"] == "reserved")
                self._write(i + 1, status)
