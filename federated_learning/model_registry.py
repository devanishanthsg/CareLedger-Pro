"""Single-writer, trusted local filesystem registry. No network or optimizer."""
from functools import wraps
from contextvars import ContextVar

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
from threading import Lock
from types import SimpleNamespace

from .admission import MAX_TOTAL, SITES, _operation
from .contribution_manifest import Manifest
from .global_state import restore
from .model_artifacts import Lineage, _canonical, initial_record, verify_initial
from .model_lifecycle import Lifecycle, _successor

_LOCK = Lock()
_LIMIT = 16384


disk_observer = ContextVar("registry_disk", default=None)


def disk_event(path, event, extra=0):
    observer = disk_observer.get()
    if observer is not None:
        observer(path, event, extra)


class Unconfirmed(RuntimeError):
    """Reopen and reconcile the same request before taking further action."""


def _check(ok):
    if not ok:
        raise ValueError("registry verification failed")


def _locked(method):
    @wraps(method)
    def run(*args, **kwargs):
        with _LOCK:
            try:
                return method(*args, **kwargs)
            except (OSError, ValueError, TypeError, KeyError, AttributeError,
                    ArithmeticError, IndexError, RecursionError):
                raise ValueError("registry operation rejected") from None
    return run


def _sha(data):
    return sha256(data).hexdigest()


def _key(value):
    _check(type(value) is str and re.fullmatch("[a-f0-9]{64}", value))
    return value


def _number(value, minimum=0, maximum=2**32 - 1):
    _check(type(value) is int and minimum <= value <= maximum)
    return value


def _inspect(path, directory=False):
    info = path.lstat()
    _check(not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    _check(stat.S_ISDIR(info.st_mode) if directory else
           stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and 0 < info.st_size <= _LIMIT)


def _root(path):
    _check(path.is_absolute() and ".." not in path.parts and path != path.parent)
    for part in (*reversed(path.parents), path):
        _inspect(part, True)


def _read(path):
    _inspect(path)
    with path.open("rb") as stream:
        data = stream.read(_LIMIT + 1)
    _check(0 < len(data) <= _LIMIT)
    return data


def _object(data):
    obj = json.loads(data.decode("ascii"))
    _check(type(obj) is dict and _canonical(obj) == data)
    return obj


def _blob(root, kind, key):
    data = _read(root / (kind + _key(key)))
    _check(_sha(data) == key)
    return data


def _stage(root, data):
    disk_event(root, "reserve", len(data))
    _check(shutil.disk_usage(root).free >= 2**30 + len(data) + 65536)
    with tempfile.NamedTemporaryFile(dir=root, prefix="stage-", delete=False) as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
        path = Path(stream.name)
    disk_event(root, "create")
    _check(_read(path) == data)
    return path


def _install(root, kind, data):
    key = _sha(data)
    path = root / (kind + key)
    try:
        path.lstat()
    except FileNotFoundError:
        staged = _stage(root, data)
        if os.name == "nt":
            os.rename(staged, path)  # Windows refuses an existing destination.
        else:
            os.link(staged, path)
            staged.unlink()
        disk_event(root, "install")
    _check(_blob(root, kind, key) == data)
    return key


def _version(record, previous):
    doc = dict(schema="careledger-local-version-v1", lineage_id=record.lineage_id,
               version=record.version, artifact=record.fingerprint)
    if record.version:
        doc.update(previous=previous, parent_version=record.parent_version,
                   parent_sha256=record.parent_sha256, parent_record_id=record.parent_record_id,
                   round_number=record.producing_round, manifest=record.manifest.digest,
                   request_id=record.request_id, transition_id=record.transition_id,
                   record_id=record.record_id, aggregation_policy=record.aggregation_policy)
    else:
        doc.update(origin=record.origin)
    return _canonical(doc)


def _head(record, key):
    body = dict(schema="careledger-local-head-v1", lineage_id=record.lineage_id,
                version=record.version, tip=key)
    return _canonical(dict(body, checksum=_sha(_canonical(body))))


def _roster(rows, accepted=False):
    _check(type(rows) is list and 2 <= len(rows) <= len(SITES))
    counts = {}
    for row in rows:
        site = row["site"]
        _check(site in SITES and site not in counts)
        counts[site] = _number(row["observations"], 1, MAX_TOTAL)
        if accepted:
            _key(row["update_sha256"])
            _check(len(row) == 3)
        else:
            _check(len(row) == 2)
    _check(list(counts) == [s for s in SITES if s in counts])
    return counts


def _recover_link(root, parent, doc):
    line = parent.lineage
    p = line.policy
    raw = _blob(root, "manifest-", doc["manifest"])
    m = _object(raw)
    expected = _roster(m["expected"])
    accepted = _roster(m["contributors"], True)
    _check(m["participation"] in ("partial", "full"))
    _check(m["participation"] == "partial" or expected == accepted)
    _check(accepted.items() <= expected.items())
    _number(m["quorum"], 2, len(accepted))
    total = _number(sum(accepted.values()), 1, MAX_TOTAL)
    number = _number(doc["round_number"])
    policy = "m09-full-sample-v1"
    _check(raw == _canonical(dict(
        schema="careledger-contributions-v1", lineage_id=parent.lineage_id,
        session=line.session, scenario=line.scenario, round_number=number,
        task=p.task, feature=p.feature, revision=p.revision, feature_sha256=p.feature_sha256,
        policy_id=p.fingerprint, parent_version=parent.version, parent_sha256=parent.fingerprint,
        aggregation_policy=policy, candidate_sha256=doc["artifact"], total=total,
        contributors=m["contributors"], quorum=m["quorum"], participation=m["participation"],
        expected=m["expected"])))
    if p.version == 11:
        _check(list(accepted) == list(SITES) and m["participation"] == "full"
               and m["quorum"] == 3 and number == parent.version + 1 <= 3)
    request = doc["request_id"]
    _check(type(request) is str and re.fullmatch("[A-Za-z0-9_.-]{1,64}", request))
    # Rebuild record identity from stored metadata only. No candidate verification claim.
    metadata = SimpleNamespace(parent_version=parent.version, parent_sha256=parent.fingerprint,
                               round_number=number, aggregation_policy=policy,
                               payload=_blob(root, "model-", doc["artifact"]),
                               fingerprint=doc["artifact"])
    return _successor(parent, request, metadata, Manifest(raw, doc["manifest"]))


def _history(root, line, head):
    _check(_blob(root, "line-", line.lineage_id) == line.canonical())
    pointer = _object(head)
    key = pointer["tip"]
    stack = []
    for index in range(_number(pointer["version"]), -1, -1):
        raw = _blob(root, "version-", key)
        doc = _object(raw)
        _check(_number(doc["version"]) == index)
        stack.append((raw, doc))
        if index:
            key = doc["previous"]
    zero = initial_record(line)
    _check(_blob(root, "model-", zero.fingerprint) == zero.artifact.payload)
    records, requests, previous = [], set(), None
    for raw, doc in reversed(stack):
        record = _recover_link(root, records[-1], doc) if records else zero
        _check(raw == _version(record, previous))
        if records:
            _check(record.request_id not in requests)
            requests.add(record.request_id)
        records.append(record)
        previous = _sha(raw)
    _check(head == _head(records[-1], previous))
    return tuple(records)


def _commit(root, line, old, record):
    _check(shutil.disk_usage(root).free >= 2**30 + 1024**2)
    _install(root, "line-", line.canonical())
    _install(root, "model-", record.artifact.payload)
    if record.version:
        _install(root, "manifest-", record.manifest.payload)
    previous = _object(old)["tip"] if old else None
    key = _install(root, "version-", _version(record, previous))
    data = _head(record, key)
    staged = _stage(root, data)
    _check(_history(root, line, _read(staged))[-1] == record)
    target = root / "HEAD"
    if old is None:
        _check(not os.path.lexists(target))
    else:
        _check(_read(target) == old)
    try:
        os.replace(staged, target)
        disk_event(root, "replace")
        _check(_history(root, line, _read(target))[-1] == record)
    except Exception:
        raise Unconfirmed("reopen and reconcile publication") from None
    return record


class Registry:
    """Use a dedicated existing empty directory per lineage for initial creation."""

    @_locked
    def __init__(self, root, expected):
        self._root = Path(root)
        _root(self._root)
        _check(type(expected) is Lineage)
        self._line = Lineage.decode(expected.canonical())

    def _load(self):
        _root(self._root)
        data = _read(self._root / "HEAD")
        return data, _history(self._root, self._line, data)

    @_locked
    def initialize(self, initial):
        zero = verify_initial(initial, expected=self._line)
        _root(self._root)
        if any(self._root.iterdir()):
            return self._load()[1][0]
        return _commit(self._root, self._line, None, zero)

    @_locked
    def recover(self):
        return self._load()[1]

    @_locked
    def publish(self, request_id, candidate, trusted, original, *, manifest=None):
        old, history = self._load()
        working = Lifecycle._from_verified_history(history, expected=self._line)
        record = working.accept(request_id, candidate, trusted, original, manifest=manifest)
        if record.version < len(history):
            return record
        return _commit(self._root, self._line, old, record)

    @_locked
    def get(self, *, lineage_id, feature, version=None):
        _check(_key(lineage_id) == self._line.lineage_id and type(feature) is str
               and feature == self._line.feature)
        history = self._load()[1]
        return history[-1] if version is None else history[_number(version)]

    @_locked
    def distribute(self, operation, *, trusted):
        record = self._load()[1][-1]
        op, authority = _operation(operation), _operation(trusted)
        _check(op == authority and op.session == self._line.session
               and op.scenario == self._line.scenario
               and op.policy == self._line.policy
               and (op.policy.version == 1 or op.round_number == record.version + 1 <= 3)
               and op.parent_version == record.version and op.parent_sha256 == record.fingerprint
               and (record.version == 0 or op.round_number > record.producing_round))
        return restore(record.artifact.payload, op, trusted=authority)
