"""M10 in-memory version zero. No registry, publication or training."""
from dataclasses import asdict, dataclass, field, replace
from hashlib import sha256
import json
import re
import struct

import numpy as np

from machine_learning.models import serialization as wire
from machine_learning.models.state import identity
from .global_state import initialize, restore
from .local_training_config import Policy, carrier
from .training_identity import Operation
from .training_population_allocation import SCENARIOS


def _require(ok):
    if not ok:
        raise ValueError("invalid model artifact or lineage")


def _canonical(fields):
    return json.dumps(fields, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def _carrier_identity(config):
    settings = {k: struct.pack(">d", v).hex() if type(v) is float else v
                for k, v in asdict(config).items()}
    return dict(name=type(config).__name__, settings=settings)


@dataclass(frozen=True, slots=True)
class Lineage:
    session: str
    scenario: str
    feature: str
    expanded_seed: int | None = None

    @property
    def policy(self):
        return Policy.resolve(self.feature, self.expanded_seed)

    def __post_init__(self):
        _require(type(self.session) is str and re.fullmatch("[a-z][a-z0-9-]{0,63}", self.session))
        _require(type(self.scenario) is str and self.scenario in SCENARIOS)
        Policy.resolve(self.feature, self.expanded_seed)

    def canonical(self):
        policy = Policy.resolve(self.feature, self.expanded_seed)
        spec, config = carrier(policy)
        return _canonical(dict(**({} if self.expanded_seed is None else
                                  {"expanded_seed": self.expanded_seed}),
                               schema="careledger-lineage-v1", session=self.session,
                               scenario=self.scenario, task=policy.task, feature=self.feature,
                               revision=policy.revision, feature_sha256=policy.feature_sha256,
                               policy_id=policy.fingerprint, carrier=_carrier_identity(config),
                               serialization_revision=identity(spec)["revision"],
                               aggregation_policy="m09-full-sample-v1"))

    @property
    def lineage_id(self):
        return sha256(self.canonical()).hexdigest()

    @classmethod
    def decode(cls, data):
        # Rebuild the entire allowlisted document. Exact equality also excludes
        # duplicate keys, unknown fields, alternate encodings and numeric aliases.
        _require(type(data) is bytes and 0 < len(data) <= 4096)
        try:
            obj = json.loads(data.decode("ascii"))
            lineage = cls(obj["session"], obj["scenario"], obj["feature"], obj.get("expanded_seed"))
            _require(lineage.canonical() == data)
            return lineage
        except (ValueError, KeyError, TypeError, RecursionError):
            raise ValueError("invalid lineage descriptor") from None


@dataclass(frozen=True, slots=True, repr=False)
class Artifact:
    feature: str
    carrier_bytes: bytes
    serialization_revision: int
    payload: bytes
    fingerprint: str
    expanded_seed: int | None = None

    def state(self):
        spec, config = carrier(Policy.resolve(self.feature, self.expanded_seed))
        _require(type(self.serialization_revision) is int and
                 self.serialization_revision == identity(spec)["revision"] == 1)
        _require(type(self.carrier_bytes) is bytes and
                 self.carrier_bytes == _canonical(_carrier_identity(config)))
        _require(type(self.payload) is bytes and 0 < len(self.payload) <= wire.LIMIT)
        _require(type(self.fingerprint) is str and sha256(self.payload).hexdigest() == self.fingerprint)
        decoded = wire.loads(self.payload, spec)
        decoded.check(spec)
        _require(decoded.config == config and wire.dumps(decoded) == self.payload
                 and wire.fingerprint(decoded) == self.fingerprint)
        return decoded

    def __post_init__(self):
        self.state()


@dataclass(frozen=True, slots=True, repr=False)
class InitialRecord:
    lineage: Lineage
    lineage_id: str
    artifact: Artifact
    version: int = field(default=0, init=False)
    origin: str = field(default="m08-zero-v1", init=False)
    parent_version: None = field(default=None, init=False)
    parent_sha256: None = field(default=None, init=False)
    producing_round: None = field(default=None, init=False)

    @property
    def fingerprint(self):
        return self.artifact.fingerprint

    @property
    def version_id(self):
        return self.lineage_id, self.version


def initial_record(lineage):
    _require(type(lineage) is Lineage)
    descriptor = replace(lineage)
    policy = descriptor.policy
    spec, config = carrier(policy)
    state = initialize(policy)
    state.check(spec)
    w, b = state.extract()
    _require(state.config == config and w.shape == (1, spec.dimension) and b.shape == (1,)
             and w.dtype == b.dtype == np.float64 and not np.any(w) and not np.any(b))
    artifact = Artifact(policy.feature, _canonical(_carrier_identity(config)), 1,
                        wire.dumps(state), wire.fingerprint(state), descriptor.expanded_seed)
    return InitialRecord(descriptor, descriptor.lineage_id, artifact)


def verify_initial(record, *, expected):
    """Return a fresh trusted reconstruction only after exact record comparison."""
    try:
        _require(type(record) is InitialRecord and type(record.lineage) is Lineage
                 and type(record.artifact) is Artifact and type(record.version) is int
                 and type(record.origin) is str and type(record.lineage_id) is str
                 and record.parent_version is record.parent_sha256 is record.producing_round is None)
        fresh = initial_record(expected)
        _require(replace(record.lineage) == fresh.lineage)
        record.artifact.state()
        _require(record == fresh)
        return fresh
    except (ValueError, AttributeError, TypeError, KeyError, OverflowError):
        raise ValueError("invalid initial record") from None


def restore_initial(record, operation, *, expected, trusted):
    fresh = verify_initial(record, expected=expected)
    for op in (operation, trusted):
        _require(type(op) is Operation and type(op.policy) is Policy)
        checked = replace(op, policy=replace(op.policy))
        _require(checked.session == fresh.lineage.session and checked.scenario == fresh.lineage.scenario
                 and checked.policy == fresh.lineage.policy
                 and checked.parent_version == 0 and checked.parent_sha256 == fresh.fingerprint)
    return restore(fresh.artifact.payload, operation, trusted=trusted)
