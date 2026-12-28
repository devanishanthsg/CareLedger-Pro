"""Registry-bound immutable trainable parameters, without estimator state."""
from dataclasses import dataclass, field
import json
from pathlib import Path

import numpy as np

from machine_learning.feature_engineering import diabetes, heart, readmission
from machine_learning.feature_engineering.compatibility import digest, require_compatible
from machine_learning.feature_engineering.schemas import Specification
from .config import Config, HeartConfig, ReadmissionConfig, require


REGISTRY = Path(__file__).resolve().parents[2] / "docs/m03/feature-registry.json"
_SUPPORTED = {
    ("diabetes", "1"): (diabetes.MINIMAL, "diabetes-minimal-v1", Config),
    ("diabetes", "2"): (diabetes.EXPANDED, "diabetes-expanded-v2", Config),
    ("heart", "1"): (heart.MINIMAL, "heart-minimal-v1", HeartConfig),
    ("heart", "2"): (heart.EXPANDED, "heart-expanded-v2", HeartConfig),
    ("readmission", "1"): (readmission.MINIMAL, "readmission-minimal-v1", ReadmissionConfig),
    ("readmission", "2"): (readmission.EXPANDED, "readmission-expanded-v2", ReadmissionConfig),
}


def config_type(spec):
    require(type(spec) is Specification and (spec.task, spec.version) in _SUPPORTED)
    return _SUPPORTED[spec.task, spec.version][2]


def identity(spec):
    require(type(spec) is Specification and (spec.task, spec.version) in _SUPPORTED)
    canonical, expected_id, _ = _SUPPORTED[spec.task, spec.version]
    require_compatible(canonical, spec)
    entries = [e for e in json.loads(REGISTRY.read_bytes())
               if e["task"] == spec.task and e["version"] == spec.version]
    require(len(entries) == 1)
    require(entries[0]["id"] == expected_id)
    entry = entries[0]
    require(entry["sha256"] == digest(spec) and entry["classes"] == [0, 1])
    require(entry["dimension"] == spec.dimension and entry["dtype"] == spec.dtype)
    require(tuple(entry["outputs"]) == spec.outputs and tuple(entry["inputs"]) == spec.inputs)
    return dict(architecture="binary-logistic", revision=1, task=spec.task,
                feature_id=entry["id"], feature_revision=spec.version,
                feature_sha256=entry["sha256"], dimension=spec.dimension,
                classes=[0, 1], dtype="float64")


def validated(array, shape):
    require(type(array) is np.ndarray and array.dtype == np.float64 and array.shape == shape)
    require(np.isfinite(array).all())
    return array.tobytes()


@dataclass(frozen=True, slots=True, init=False)
class State:
    spec: Specification
    config: Config
    _weights: bytes = field(repr=False)
    _bias: bytes = field(repr=False)

    def __init__(self, spec, config, coef, intercept):
        identity(spec)
        require(type(config) is config_type(spec))
        object.__setattr__(self, "spec", spec)
        object.__setattr__(self, "config", config)
        object.__setattr__(self, "_weights", validated(coef, (1, spec.dimension)))
        object.__setattr__(self, "_bias", validated(intercept, (1,)))

    @classmethod
    def zero(cls, spec, config=Config()):
        identity(spec)
        return cls(spec, config, np.zeros((1, spec.dimension)), np.zeros(1))

    def extract(self):
        return (np.frombuffer(self._weights, dtype=np.float64).reshape(1, -1).copy(),
                np.frombuffer(self._bias, dtype=np.float64).copy())

    def check(self, expected):
        require_compatible(expected, self.spec)
        identity(expected)
