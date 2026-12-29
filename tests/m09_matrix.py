"""One approved M09 Task 04 synthetic matrix. Excluded from unittest discovery."""
import ctypes
from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path
from time import perf_counter, process_time

import numpy as np

from federated_learning import admission as a
from federated_learning.aggregation import aggregate
from federated_learning.candidate_verification import verify_candidate
from federated_learning.global_state import initialize
from federated_learning.local_training import Result
from federated_learning.local_training_config import Policy
from federated_learning.training_identity import Operation
from machine_learning.models import serialization as wire
from machine_learning.models.state import State

PROFILES = ("diabetes-expanded-v2", "heart-minimal-v1", "heart-expanded-v2",
            "readmission-minimal-v1", "readmission-expanded-v2")
# All three expected counts, accepted indices and synthetic scenario tag.
CASES = {"A": ((20, 20, 20), (0, 1, 2), "iid-proxy"),
         "B": ((50, 30, 20), (0, 1, 2), "quantity-skew"),
         "C": ((25, 10, 25), (0, 2), "iid-proxy"),
         "D": ((80, 10, 20), (0, 2), "quantity-skew")}


def check(ok):
    if not ok:
        raise RuntimeError("synthetic verification failed")


def prepare(feature, case):
    counts, indices, scenario = CASES[case]
    policy = Policy.reference(feature)
    parent = initialize(policy)
    roster = tuple(a.Expected(Operation(
        session="synthetic-" + case.lower(), site=site, scenario=scenario,
        policy=policy, round_number=1, parent_version=0,
        parent_sha256=wire.fingerprint(parent)), count)
        for site, count in zip(a.SITES, counts, strict=True))
    rows, arrays = [], []
    for i in indices:
        w = np.array([[((j + i) % 5 - 2) / 4 for j in range(parent.spec.dimension)]])
        b = np.array([(-0.75, 0., 0.5)[i]])
        arrays.append((w, b))
        state = State(parent.spec, parent.config, w, b)
        result = Result(replace(roster[i].operation), state, wire.fingerprint(state), counts[i], 0.)
        rows.append(a.Contribution(result, "completed", "full", 1, counts[i]))
    return a.Context(roster, partial=len(indices) == 2), rows, arrays


def reference(arrays, counts):
    total = sum(counts)
    weights = tuple(float(Fraction(n, total)) for n in counts)
    expected = []
    for group in zip(*arrays, strict=True):
        values = np.empty_like(group[0])
        for index in np.ndindex(values.shape):
            exact = sum(Fraction.from_float(float(x[index])) * n
                        for x, n in zip(group, counts, strict=True)) / total
            values[index] = float(exact)
        expected.append(values)
    return total, weights, expected


def measure(function, *args, **kwargs):
    start = perf_counter()
    result = function(*args, **kwargs)
    return result, perf_counter() - start


def matrix():
    start, cpu = perf_counter(), process_time()
    records = []
    for profile in PROFILES:
        for case, (all_counts, indices, scenario) in CASES.items():
            ctx, rows, arrays = prepare(profile, case)
            counts = tuple(all_counts[i] for i in indices)
            sites = tuple(a.SITES[i] for i in indices)
            snapshot = a.admit(ctx, rows)
            check(tuple(e.observations for e in snapshot.entries) == counts)
            (total, weights, expected), ref_time = measure(reference, arrays, counts)
            runs, primary, verification = [], [], []
            for order in (rows, rows[::-1]):
                out, elapsed = measure(aggregate, ctx, order)
                primary.append(elapsed)
                success, elapsed = measure(verify_candidate, out, ctx, order, snapshot=snapshot)
                verification.append(elapsed)
                check(success is True and out.total == total and out.weights == weights
                      and out.sites == sites and out.scenario == scenario)
                state = out.state()
                check(wire.dumps(state) == out.payload and wire.fingerprint(state) == out.fingerprint)
                for k, x in enumerate(state.extract()):
                    check(x.dtype == np.float64 and x.shape == expected[k].shape
                          and np.isfinite(x).all() and np.array_equal(x, expected[k]))
                    group = [pair[k] for pair in arrays]
                    check((x >= np.minimum.reduce(group)).all() and (x <= np.maximum.reduce(group)).all())
                runs.append((out, success))
            check(runs[0] == runs[1])
            records.append(dict(profile=profile, case=case, scenario=scenario, sites=sites,
                                expected_counts=all_counts, accepted_counts=counts, total=total,
                                weights=weights, payload_bytes=len(out.payload),
                                synthetic_state_sha256=out.fingerprint, identical=True,
                                reference_match=True, verified_both=True, primary_s=primary,
                                verification_s=verification, reference_s=ref_time))
    primary = sum(sum(r["primary_s"]) for r in records)
    verification = sum(sum(r["verification_s"]) for r in records)
    peak = (ctypes.c_size_t * 10)()
    check(ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), peak, ctypes.sizeof(peak)))
    return dict(scope="M09 Task 04 synthetic only, sequential local CPU",
                policy="m09-full-sample-v1", order="ascending then descending",
                participation="A/B full, C/D explicit partial, quorum two",
                primary_calls=sum(len(r["primary_s"]) for r in records),
                verification_calls=sum(len(r["verification_s"]) for r in records),
                recomputations=sum(len(r["verification_s"]) for r in records),
                reference_batches=len(records), reproducible_pairs=sum(r["identical"] for r in records),
                primary_s=primary, verification_s=verification, verification_to_primary=verification/primary,
                reference_s=sum(r["reference_s"] for r in records),
                matrix_s=perf_counter()-start, cpu_s=process_time()-cpu,
                windows_process_peak_working_set_bytes=peak[8 // ctypes.sizeof(ctypes.c_size_t)],
                records=records)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] != ["--authorized-task04"]:
        raise SystemExit("explicit one-time approval required")
    target = Path(__file__).resolve().parents[1] / "docs/m09/synthetic-verification-results.json"
    with target.open("x", encoding="utf-8", newline="\n") as stream:
        evidence = matrix()
        json.dump(evidence, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print({k: v for k, v in evidence.items() if k != "records"})
