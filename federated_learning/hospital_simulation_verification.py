"""Read-free checks of aggregate evidence only. Never return private measurements."""
from fractions import Fraction
from math import isfinite

from . import partitioning as p


def _check(condition):
    if not condition:
        raise ValueError("inconsistent aggregate evidence")


def _time(record):
    _check(set(record) == {"wall_seconds", "cpu_seconds"})
    for value in record.values():
        _check(type(value) in (float, int) and isfinite(value) and value >= 0)


def _sites(rows, scenario, expected):
    _check(type(rows) is list and len(rows) == 3)
    totals = dict(groups=0, observations=0, negative=0, positive=0)
    for site, weight, row in zip(p.SITES, p.targets(scenario, 7101), rows, strict=True):
        _check(set(row) == set(totals) | {"site", "accepted", "both_classes", "share",
                                         "prevalence", "share_gap", "prevalence_gap"})
        _check(row["site"] == site and row["accepted"] is True and row["both_classes"] is True)
        for field in totals:
            _check(type(row[field]) is int and row[field] > 0)
            totals[field] += row[field]
        size = row["observations"]
        _check(row["groups"] <= size == row["positive"] + row["negative"])
        share = Fraction(size, expected["records"])
        rate = Fraction(row["positive"], size)
        gap = abs(share - Fraction(weight, 30))
        drift = abs(rate - Fraction(expected["positive"], expected["records"]))
        _check(gap <= p.SHARE and drift <= p.RATE)
        for field, value in zip(("share", "prevalence", "share_gap", "prevalence_gap"),
                                (share, rate, gap, drift)):
            _check(row[field] == str(value))
    totals["records"] = totals.pop("observations")
    _check(all(expected[k] == v for k, v in totals.items()))


def reconcile(first, second, manifest, names, protocol, public):
    """Validate existing receipt layouts without accepting a path or doing extraction."""
    try:
        _check(set(first) == {"authentication", "studies", "total", "peak_bytes", "protocol"})
        _check(set(second) == {"authentication", "studies", "total", "peak_working_set_bytes",
                               "aggregate_match", "aligned", "conserved"})
        for receipt, peak in ((first, "peak_bytes"), (second, "peak_working_set_bytes")):
            _time(receipt["authentication"])
            _time(receipt["total"])
            _check(type(receipt[peak]) is int and receipt[peak] > 0)
            _check(set(receipt["studies"]) == set(names) == set(manifest["studies"]))
        _check(first["protocol"] == protocol)
        _check(protocol["algorithm"] == "whole-group-sha256" and protocol["version"] == p.VERSION
               and protocol["seed"] == p.SEED and protocol["conservation"] is True
               and protocol["in_memory_replay"] is True)
        _check(all(second[k] is True for k in ("aggregate_match", "aligned", "conserved")))
        _check(all(public[k] is True for k in ("task03_aggregate_match", "alignment",
                                             "conservation", "training_only")))
        _check(public["historical_membership_equality"] == "unverified")
        scenarios = ["iid-proxy", "quantity-skew"]
        _check(protocol["scenarios"] == scenarios)
        cases = scopes = 0
        for task, contexts in names.items():
            a, b = first["studies"][task], second["studies"][task]
            _check(set(a) == {"contexts", "extraction", "cases"} and a["contexts"] == contexts)
            _check(set(b) == {"preparation", "scenarios"})
            _time(a["extraction"])
            _time(b["preparation"])
            _check(set(a["cases"]) == set(b["scenarios"]) == set(scenarios))
            expected = manifest["studies"][task]["partitions"]["training"]
            for scenario in scenarios:
                x, y = a["cases"][scenario], b["scenarios"][scenario]
                _check(set(x) == {"sites", "allocation_and_replay"})
                _check(set(y) == {"checks", "reconstruction", "verified"})
                _time(x["allocation_and_replay"])
                _time(y["checks"])
                _time(y["reconstruction"])
                _sites(x["sites"], scenario, expected)
                _check(type(y["verified"]) is int and y["verified"] == 3 * len(contexts))
                cases += 1
                scopes += y["verified"]
        _check(cases == protocol["verified"] == public["scenarios_reconstructed"] == 6)
        _check(scopes == public["training_scopes_verified"] == 30)
        return cases, scopes
    except (TypeError, KeyError, AttributeError, ArithmeticError, ValueError):
        raise ValueError("inconsistent aggregate evidence") from None
