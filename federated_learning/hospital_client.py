"""Logical, single-process training scopes. Only trusted preparation issues handles."""
from dataclasses import dataclass
import numpy as np

from machine_learning.models.state import identity
from . import training_population_allocation as source


@dataclass(frozen=True, slots=True, eq=False)
class Scope:
    site: str
    scenario: str
    task: str
    feature: str
    revision: str
    width: int
    count: int
    feature_sha256: str
    population: str
    eligibility: str
    split: str


def _validate(x, y, width, count):
    source.require(type(x) is np.ndarray and x.dtype == np.float32
                   and x.shape == (count, width) and np.isfinite(x).all())
    source.require(type(y) is np.ndarray and y.dtype == np.uint8
                   and y.shape == (count,) and np.array_equal(np.unique(y), [0, 1]))


class HospitalClient:
    """Each instance owns one site and one expiring scope. No row selectors."""
    __slots__ = ("_site", "_state", "_scope", "_buffers")

    def __init__(self, site):
        source.require(type(site) is str and site in source.engine.SITES)
        self._site = site
        self._state = "uninitialized"
        self._scope = self._buffers = None

    @property
    def state(self):
        return self._state

    def _prepare(self, scenario, spec, count, x, y, *, population):
        """Trusted issuer only, after stream completion and assignment checks."""
        if self._state != "uninitialized":
            raise PermissionError("illegal transition")
        self._state = "preparing"
        try:
            source.require(type(scenario) is str and scenario in source.SCENARIOS)
            source.require(population in ("synthetic", "verified-training"))
            source.require(type(count) is int and count > 0)
            info = identity(spec)
            source.require((spec, spec.dimension) in source.CONTEXTS[spec.task])
            _validate(x, y, spec.dimension, count)
            self._buffers = x.tobytes(), y.tobytes()
            self._scope = Scope(self._site, scenario, spec.task, info["feature_id"],
                                spec.version, spec.dimension, count, info["feature_sha256"],
                                population, "M02-04.1", "M02-05.1")
            self._state = "ready"
            return self._scope
        except BaseException:
            self._scope = self._buffers = None
            self._state = "failed"
            raise

    def dataset(self, scope, *, partition="training"):
        if (self._state != "ready" or scope is not self._scope
                or type(partition) is not str or partition != "training"):
            raise PermissionError("invalid local scope")
        x, y = self._buffers
        return (np.frombuffer(x, np.float32).reshape(scope.count, scope.width),
                np.frombuffer(y, np.uint8))

    def metadata(self):
        result = dict(site=self._site, state=self._state)
        if self._state == "ready":
            s = self._scope
            result.update(task=s.task, scenario=s.scenario, feature=s.feature, revision=s.revision)
        return result

    def close(self):
        self._scope = self._buffers = None
        self._state = "closed"

    def __reduce_ex__(self, protocol):
        raise TypeError("local clients cannot be serialized or copied")
