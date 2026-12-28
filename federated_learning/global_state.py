"""Synthetic initialization and strict restoration only. No optimization."""
from hashlib import sha256

from machine_learning.models import serialization
from machine_learning.models.config import require
from machine_learning.models.state import State
from .local_training_config import carrier
from .training_identity import Operation


def initialize(policy):
    spec, config = carrier(policy)
    return State.zero(spec, config)


def restore(payload, operation, *, trusted):
    """trusted must come from independent local authority, never the payload source."""
    require(type(trusted) is Operation and type(operation) is Operation and operation == trusted)
    require(type(payload) is bytes and 0 < len(payload) <= serialization.LIMIT)
    require(sha256(payload).hexdigest() == trusted.parent_sha256)
    spec, config = carrier(trusted.policy)
    decoded = serialization.loads(payload, spec)
    decoded.check(spec)
    require(decoded.config == config and serialization.dumps(decoded) == payload)
    local = State(spec, config, *decoded.extract())
    require(serialization.dumps(local) == payload)
    return local
