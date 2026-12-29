"""Closed reference and M11 expanded execution policies, separate from revision 1 state metadata."""
from dataclasses import replace, asdict, dataclass
from hashlib import sha256
import json

from machine_learning.feature_engineering import diabetes, heart, readmission
from machine_learning.models.state import config_type, identity
from machine_learning.models.config import require


# Canonical spec, carrier epochs, constant step, L2. Never use carrier epochs as a budget.
_REFERENCE = {
    "diabetes-expanded-v2": (diabetes.EXPANDED, 10, 0.01, 0.0001),
    "heart-minimal-v1": (heart.MINIMAL, 50, 0.01, 0.001),
    "heart-expanded-v2": (heart.EXPANDED, 50, 0.01, 0.001),
    "readmission-minimal-v1": (readmission.MINIMAL, 10, 0.001, 0.001),
    "readmission-expanded-v2": (readmission.EXPANDED, 10, 0.001, 0.0001),
}


def _reference(feature):
    require(type(feature) is str and feature in _REFERENCE)
    return _REFERENCE[feature]


@dataclass(frozen=True, slots=True, kw_only=True)
class Policy:
    task: str
    feature: str
    revision: str
    feature_sha256: str
    eta0: float
    alpha: float
    version: int = 1
    local_epochs: int = 1
    experiment_seed: int = 42
    weighting: str = "unweighted"
    lifecycle: str = "fresh-per-epoch"

    @classmethod
    def reference(cls, feature):
        spec, _, eta, alpha = _reference(feature)
        return cls(task=spec.task, feature=feature, revision=spec.version,
                   feature_sha256=identity(spec)["feature_sha256"], eta0=eta, alpha=alpha)

    @classmethod
    def expanded(cls, feature, seed):
        return replace(cls.reference(feature), version=11, experiment_seed=seed)

    @classmethod
    def resolve(cls, feature, seed):
        return cls.reference(feature) if seed is None else cls.expanded(feature, seed)

    @property
    def expanded_seed(self):
        return None if self.version == 1 else self.experiment_seed

    def __post_init__(self):
        spec, _, eta, alpha = _reference(self.feature)
        info = identity(spec)
        require(all(type(s) is str for s in (self.task, self.revision, self.feature_sha256,
                                              self.weighting, self.lifecycle)))
        require((self.task, self.feature, self.revision, self.feature_sha256) ==
                (info["task"], info["feature_id"], info["feature_revision"], info["feature_sha256"]))
        require(all(type(v) is int for v in (self.version, self.local_epochs, self.experiment_seed)))
        require(self.local_epochs == 1)
        if self.version == 11:
            require(self.experiment_seed in (42, 123, 2026) and self.feature in
                    ("diabetes-expanded-v2", "heart-minimal-v1", "readmission-minimal-v1"))
        else:
            require((self.version, self.experiment_seed) == (1, 42))
        require(type(self.eta0) is float and type(self.alpha) is float)
        require((self.eta0, self.alpha) == (eta, alpha))
        require(self.weighting == "unweighted" and self.lifecycle == "fresh-per-epoch")

    @property
    def fingerprint(self):
        data = json.dumps(asdict(self), sort_keys=True, separators=(",", ":"), allow_nan=False)
        return sha256(data.encode("ascii")).hexdigest()


def carrier(policy):
    require(type(policy) is Policy)
    spec, epochs, eta, alpha = _reference(policy.feature)
    require(replace(policy) == Policy.resolve(policy.feature, policy.expanded_seed))
    return spec, config_type(spec)(seed=policy.experiment_seed, epochs=epochs, eta0=eta, alpha=alpha, threshold=0.5)
