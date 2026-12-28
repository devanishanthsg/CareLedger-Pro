"""Small, in-memory preprocessing contracts. No executable serialization."""
from dataclasses import dataclass, field
from math import isfinite
from types import MappingProxyType
from typing import Callable


class BoundaryError(ValueError):
    """Workflow violation. Never include source tokens in messages."""


def require(ok):
    if not ok:
        raise BoundaryError("Invalid preprocessing input or incompatible provenance")


def freeze(value):
    """Own every container. Reject arrays, mutable custom types and nonfinite numbers."""
    if value is None or type(value) in (str, bool, int):
        return value
    if type(value) is float:
        require(isfinite(value))
        return value
    if type(value) in (list, tuple):
        return tuple(freeze(item) for item in value)
    if type(value) in (dict, MappingProxyType):
        require(all(type(key) is str for key in value))
        return MappingProxyType({key: freeze(item) for key, item in value.items()})
    raise BoundaryError("Unsupported state type")


@dataclass(frozen=True, slots=True)
class Binding:
    study: str
    sources: tuple
    eligibility: str
    split: str
    assignment_sha256: str
    schema_version: str
    features: tuple
    counts: tuple

    def __post_init__(self):
        for key in ("sources", "features", "counts"):
            object.__setattr__(self, key, freeze(getattr(self, key)))


@dataclass(frozen=True, slots=True)
class Operation:
    binding: Binding
    name: str
    version: str
    config: dict = field(repr=False)
    learn: Callable = field(repr=False)
    apply: Callable = field(repr=False)

    def __post_init__(self):
        require(type(self.binding) is Binding)
        require(all(type(x) is str and x.strip() for x in (self.name, self.version)))
        require(callable(self.learn) and callable(self.apply))
        require(type(self.config) in (dict, MappingProxyType))
        object.__setattr__(self, "config", freeze(self.config))


@dataclass(frozen=True, slots=True, repr=False)
class FittedState:
    binding: Binding
    operation: str
    version: str
    config: object
    parameters: object
    training_count: int
    fit_partition: str = "training"

    def __post_init__(self):
        require(type(self.binding) is Binding and self.fit_partition == "training")
        require(self.training_count == self.binding.counts[0] > 0)
        require(self.parameters is not None)
        object.__setattr__(self, "config", freeze(self.config))
        object.__setattr__(self, "parameters", freeze(self.parameters))
