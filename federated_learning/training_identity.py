"""Internal expected round identity and paired synthetic seed schedule."""
from dataclasses import dataclass
from hashlib import sha256
import json
import re

from machine_learning.models.config import require
from .local_training_config import Policy
from .partitioning import SITES
from .training_population_allocation import SCENARIOS


def _index(value):
    require(type(value) is int and 0 <= value < 2**32)


@dataclass(frozen=True, slots=True, kw_only=True)
class Operation:
    session: str
    policy: Policy
    scenario: str
    site: str
    round_number: int
    parent_version: int
    parent_sha256: str

    def __post_init__(self):
        require(type(self.session) is str and re.fullmatch("[a-z][a-z0-9-]{0,63}", self.session))
        require(type(self.policy) is Policy)
        require(type(self.scenario) is str and self.scenario in SCENARIOS)
        require(type(self.site) is str and self.site in SITES)
        _index(self.round_number)
        _index(self.parent_version)
        require(type(self.parent_sha256) is str and re.fullmatch("[0-9a-f]{64}", self.parent_sha256))

    @property
    def policy_id(self):
        return self.policy.fingerprint


def seed_input(operation, purpose, epoch):
    """Index encoding is independent of the policy's permitted execution budget."""
    require(type(operation) is Operation)
    require(type(purpose) is str and purpose in ("order", "estimator"))
    _index(epoch)
    policy = operation.policy
    fields = [f"careledger/m08/{purpose}/v1", policy.experiment_seed, policy.task,
              operation.scenario, operation.site, operation.round_number, epoch]
    return json.dumps(fields, separators=(",", ":")).encode("ascii")


def derive_seed(operation, purpose, epoch):
    return int.from_bytes(sha256(seed_input(operation, purpose, epoch)).digest()[:4], "big")
