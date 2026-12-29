"""M08 Task 04. Trusted Windows operator only, no caller-supplied data or paths."""
import ctypes
import json
import os
from pathlib import Path
from time import monotonic, process_time

import numpy as np
from threadpoolctl import threadpool_limits

from machine_learning.models import serialization as wire
from . import scoped_dataset as scoped
from . import training_population_allocation as source
from .global_state import initialize
from .hospital_client import HospitalClient
from .local_training import train_local
from .local_training_config import Policy
from .training_identity import Operation
from .training_population_allocation import require

_PROJECT = Path(__file__).resolve().parents[1]
_ROOT = _PROJECT.with_name(_PROJECT.name + "-data")
_RECEIPT = _ROOT / "simulation/m08/task04.json"
_FEATURE = "heart-minimal-v1"
_COUNT = 72


def _peak():
    buf = (ctypes.c_size_t * 10)()
    require(ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), buf, ctypes.sizeof(buf)))
    peak = buf[8 // ctypes.sizeof(ctypes.c_size_t)]
    require(0 < peak <= 512 * 1024**2)
    return peak


def _identity():
    policy = Policy.reference(_FEATURE)
    require(policy.feature_sha256 == "f5204aefc0c6c75943e2c5d9798df4fcb20e31b64a0f0db7196c8c34be4a834b")
    require((policy.local_epochs, policy.experiment_seed, policy.eta0, policy.alpha) ==
            (1, 42, 0.01, 0.001))
    return Operation(session="m08-task04", policy=policy, site="sim-a", scenario="iid-proxy",
                     round_number=0, parent_version=0, parent_sha256=wire.fingerprint(initialize(policy)))


def _prepare(client):
    prior = json.loads((_ROOT / "simulation/m07/task03.json").read_bytes())
    require(source.public_status(prior) == prior["protocol"])
    manifest, names = source._metadata()
    study = manifest["studies"]["heart"]
    expected = study["partitions"]["training"]
    history = prior["studies"]["heart"]
    require(history["contexts"] == names["heart"] and names["heart"][0] == _FEATURE)
    require(expected["records"] == expected["groups"] == 216)
    require(manifest["source_sha256"]["heart"] ==
            "a74b7efa387bc9d108d7d0115d831fe9b414b29ae7124f331b622b4efa0427c8")
    session = source.boundaries.VerifiedPartitions(_ROOT)
    binding = session.binding("heart")
    require(dict(binding.sources) == manifest["source_sha256"]
            and binding.assignment_sha256 == study["assignment_sha256"])
    matrix, labels, indices, groups = scoped._buffers(session, "heart", expected)
    sites, summaries = scoped._membership(groups, "iid-proxy", history["cases"]["iid-proxy"]["sites"])
    rows = np.flatnonzero(sites[indices] == 0)
    summary = summaries[0]
    require(summary.site == source.engine.SITES[0] == "sim-a")
    require(rows.size == summary.observations == _COUNT and labels[rows].sum() == summary.positive)
    spec = source.heart.MINIMAL
    require(spec.inputs == ("age", "cp", "trestbps") and spec.dimension == 6)
    scope = client._prepare("iid-proxy", spec, _COUNT, matrix[rows, :6], labels[rows],
                            population="verified-training")
    x, y = client.dataset(scope, partition="training")
    require(np.array_equal(x, matrix[rows, :6]) and np.array_equal(y, labels[rows]))
    return scope


def _write(stream, fields):
    data = json.dumps(fields, sort_keys=True, allow_nan=False).encode("ascii")
    stream.seek(0)
    require(stream.write(data) == len(data))
    stream.truncate()
    stream.flush()
    os.fsync(stream.fileno())


class _Permit:
    """Single trusted process. Exclusive creation also arbitrates concurrent launches."""
    __slots__ = ("client", "scope", "operation", "receipt", "completed", "visits")

    def __init__(self, client, *, approved=False):
        if approved is not True:
            raise PermissionError("explicit Task 04 approval required")
        require(_PROJECT == Path("D:/CareLedger-Pro") and _RECEIPT.parent.resolve(strict=True)
                == _RECEIPT.parent and not _RECEIPT.exists())
        self.operation = _identity()
        self.client = client
        self.receipt = None
        self.completed = self.visits = 0
        self.scope = _prepare(client)

    def authorize(self, client, scope, operation):
        require(self.receipt is None and self.client is client and self.scope is scope)
        require(scope.population == "verified-training" and scope.count == _COUNT)
        require(operation == self.operation == _identity())

    def _reserve(self, operation, n):
        self.authorize(self.client, self.scope, operation)
        require(n == _COUNT and operation.policy.local_epochs * n == _COUNT)
        _peak()
        self.receipt = _RECEIPT.open("xb")
        _write(self.receipt, dict(authorization="consumed", verified=False))


def run(*, approved=False):
    """Return timing and resource measurements only. Never retry an attempt."""
    start, cpu = monotonic(), process_time()
    client = HospitalClient("sim-a")
    permit = None
    try:
        with threadpool_limits(limits=1):
            permit = _Permit(client, approved=approved)
            op = permit.operation
            parent = initialize(op.policy)
            payload = wire.dumps(parent)
            result = train_local(client, permit.scope, payload, op, trusted=_identity(),
                                 budget=permit, deadline=start + 900)
            require(result.operation == op and result.epochs == permit.completed == 1)
            require(result.observations == result.visits == permit.visits == _COUNT)
            result.state.check(source.heart.MINIMAL)
            require(wire.dumps(parent) == payload and wire.fingerprint(parent) == op.parent_sha256)
            require(result.update_sha256 == wire.fingerprint(result.state) != op.parent_sha256)
            timing = dict(seconds=monotonic() - start, cpu_seconds=process_time() - cpu,
                          local_seconds=result.elapsed_seconds, peak_bytes=_peak())
            require(timing["seconds"] < 900)
            _write(permit.receipt, dict(authorization="consumed", verified=True, fits=1,
                                        visits=result.visits, policy=op.policy_id, seed=7101,
                                        feature=_FEATURE, site=op.site, scenario=op.scenario, **timing))
            return timing
    finally:
        client.close()
        if permit is not None and permit.receipt is not None:
            permit.receipt.close()
