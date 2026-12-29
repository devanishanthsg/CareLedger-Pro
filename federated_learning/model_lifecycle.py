"""Atomic, process-local advancement of one authorized lineage."""
from copy import deepcopy
from dataclasses import dataclass, replace
from hashlib import sha256
import re
from threading import Lock

from .candidate_verification import _matches
from .contribution_manifest import Manifest, _check, _prepare
from .model_artifacts import Artifact, InitialRecord, Lineage, _canonical, verify_initial


def _require(ok):
    if not ok:
        raise ValueError("model transition rejected")


def _next(version):
    _require(type(version) is int and 0 <= version < 2**32 - 1)
    return version + 1


def _digest(schema, **fields):
    return sha256(_canonical(dict(schema=schema, **fields))).hexdigest()


@dataclass(frozen=True, slots=True, repr=False)
class Successor:
    lineage: Lineage
    lineage_id: str
    version: int
    parent_version: int
    parent_sha256: str
    parent_record_id: str
    producing_round: int
    artifact: Artifact
    manifest: Manifest
    aggregation_policy: str
    request_id: str
    transition_id: str
    record_id: str

    @property
    def fingerprint(self):
        return self.artifact.fingerprint

    @property
    def version_id(self):
        return self.lineage_id, self.version


def _successor(parent, request_id, model, manifest):
    version = _next(parent.version)
    _require(model.parent_version == parent.version and model.parent_sha256 == parent.fingerprint)
    _require(parent.producing_round is None or model.round_number > parent.producing_round)
    artifact = replace(parent.artifact, payload=model.payload, fingerprint=model.fingerprint)
    if type(parent) is InitialRecord:
        previous = _digest("careledger-version-v1", lineage_id=parent.lineage_id,
                           version=0, origin=parent.origin, content=parent.fingerprint)
    else:
        previous = parent.record_id
    transition = _digest("careledger-candidate-v1", lineage_id=parent.lineage_id,
                         parent_version=parent.version, parent_sha256=parent.fingerprint,
                         parent_record_id=previous, round_number=model.round_number,
                         candidate_sha256=artifact.fingerprint, manifest_sha256=manifest.digest,
                         aggregation_policy=model.aggregation_policy)
    identity = _digest("careledger-version-v1", lineage_id=parent.lineage_id,
                       version=version, transition_id=transition, request_id=request_id)
    return Successor(parent.lineage, parent.lineage_id, version, parent.version,
                     parent.fingerprint, previous, model.round_number, artifact, manifest,
                     model.aggregation_policy, request_id, transition, identity)


class Lifecycle:
    """One immutable tuple is the head, history and request ledger."""

    __slots__ = ("__records", "__lock")

    def __init__(self, initial, *, expected):
        self.__records = (verify_initial(initial, expected=expected),)
        self.__lock = Lock()

    @classmethod
    def _from_verified_history(cls, records, *, expected):
        """Registry-only bridge after independent reconstruction of every link."""
        instance = cls(records[0], expected=expected)
        instance.__records += deepcopy(tuple(records[1:]))
        return instance

    @property
    def head(self):
        with self.__lock:
            return deepcopy(self.__records[-1])

    @property
    def records(self):
        with self.__lock:
            return deepcopy(self.__records)

    def accept(self, request_id, candidate, trusted, original, *, manifest=None):
        _require(type(request_id) is str and re.fullmatch("[A-Za-z0-9_.-]{1,64}", request_id))
        model, fresh = _prepare(candidate, trusted, original, self.head.lineage)
        if manifest is not None:
            _check(manifest, fresh)
        with self.__lock:
            history = self.__records
            for index in range(1, len(history)):
                prior = history[index]
                if prior.request_id == request_id:
                    replay = _successor(history[index - 1], request_id, model, fresh)
                    _require(_matches(prior, replay))
                    return deepcopy(prior)

            record = _successor(history[-1], request_id, model, fresh)
            result = deepcopy(record)
            self.__records = history + (record,)
            return result

    def verify_successor(self, record, candidate, trusted, original):
        """Require both confirmed membership and exact reconstruction from evidence."""
        _require(type(record) is Successor and type(record.version) is int)
        model, fresh = _prepare(candidate, trusted, original, self.head.lineage)
        with self.__lock:
            index = record.version
            _require(0 < index < len(self.__records))
            confirmed = self.__records[index]
            rebuilt = _successor(self.__records[index - 1], confirmed.request_id, model, fresh)
            _require(_matches(rebuilt, confirmed) and _matches(rebuilt, record))
        return True
