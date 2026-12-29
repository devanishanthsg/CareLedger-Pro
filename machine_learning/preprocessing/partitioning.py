"""Recompute M02-05.1 in memory. CLI verifies only, never replaces the freeze."""
import argparse
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import sys
import time

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

from machine_learning.data_audit import DOCS
from . import eligibility
from .grouping import collect
from .ingestion import SourceError, fingerprints, mappings, sources
from .schemas import SCHEMAS
from .validation import validated_rows

VERSION = "M02-05.1"
SEED = 42
PARTS = ("training", "validation", "testing")
TARGET = dict(zip(PARTS, (5/7, 1/7, 1/7)))
FROZEN = DOCS.parent / "m02" / "partition-manifest.json"


def require(ok):
    if not ok:
        raise SourceError("Partition or frozen manifest invariant failed")


def assign(pop):
    """Dense eligible-order tags. Fold 0 test, 1 validation, remainder train."""
    y, groups = pop.labels, pop.groups
    require(len(groups) == len(y) and set(y) == {0, 1})
    require(len(np.unique(groups)) >= 7)
    require(all(len(np.unique(groups[y == c])) >= 3 for c in (0, 1)))
    tags = np.zeros(len(y), dtype=np.uint8)
    splitter = StratifiedGroupKFold(n_splits=7, shuffle=True, random_state=SEED)
    for fold, (_, idx) in enumerate(splitter.split(y, y, groups)):
        require(np.all((idx >= 0) & (idx < len(y))) and len(np.unique(idx)) == len(idx))
        require(not tags[idx].any())
        tags[idx] = 3 if fold == 0 else 2 if fold == 1 else 1
    require(tags.all())
    return tags


def overlaps(sets):
    return {PARTS[i] + "_" + PARTS[j]: len(sets[i] & sets[j])
            for i, j in ((0, 1), (0, 2), (1, 2))}


def reconcile(pop, tags):
    y, g, pos = pop.labels, pop.groups, pop.positions
    n = len(y)
    require(n > 0 and len(g) == len(pos) == n and tags.shape == (n,))
    require(pos.dtype.kind in "iu" and pos[0] >= 0 and pos[-1] < pop.source_size)
    require(np.all(pos[1:] > pos[:-1]) and tags.dtype.kind in "iu")
    require(set(tags) == {1, 2, 3} and set(y) == {0, 1})
    membership = np.zeros(pop.source_size, dtype=np.uint8)
    membership[pos] = tags
    require(np.array_equal(np.flatnonzero(membership), pos))
    partitions, sets = {}, []
    for i, name in enumerate(PARTS, 1):
        mask = tags == i
        neg, positive = map(int, np.bincount(y[mask], minlength=2))
        require(neg and positive)
        sets.append(set(g[mask]))
        count = neg + positive
        partitions[name] = dict(records=count, groups=len(sets[-1]), negative=neg,
                                positive=positive, percent=round(100*count/n, 6),
                                positive_percent=round(100*positive/count, 6))
    cross = overlaps(sets)
    require(not any(cross.values()))
    require(sum(v["records"] for v in partitions.values()) == n)
    unique, counts = np.unique(g, return_counts=True)
    require(sum(map(len, sets)) == len(unique))
    mixed = len(np.intersect1d(g[y == 0], g[y == 1]))
    stats = dict(eligible=n, excluded=pop.source_size-n, groups=len(unique),
                 repeated_groups=int((counts > 1).sum()), mixed_groups=mixed,
                 largest_group=int(counts.max()), partitions=partitions, overlaps=cross,
                 assignment_sha256=hashlib.sha256(membership.tobytes()).hexdigest())
    return stats, membership.tobytes()


def patient_check(records, membership):
    """Independently compare original keys, bypassing the dense group IDs."""
    fields = SCHEMAS["readmission"].fields
    patient = fields.index("patient_nbr")
    code = fields.index(eligibility.DISPOSITION)
    sets = [set(), set(), set()]
    for row, tag in zip(records, membership, strict=True):
        require(bool(tag) == (eligibility.POLICY[row[code]] is None))
        if tag:
            sets[tag-1].add(row[patient])
    cross = overlaps(sets)
    require(not any(cross.values()))
    return cross


def generate(root):
    paths = sources(root)
    hashes = fingerprints(paths)
    evidence = json.loads(FROZEN.with_name("eligibility-summary.json").read_text("utf-8"))
    require(evidence["policy"] == eligibility.VERSION == "M02-04.1")
    require(hashes == evidence["sha256"] and hashes["mapping"] == eligibility.LOOKUP_SHA)
    results, assignments, durations = {}, {}, {}
    try:
        tables = mappings(paths["mapping"][0])
        eligibility.check_mapping(tables[eligibility.DISPOSITION])
        for name, schema in SCHEMAS.items():
            start = time.perf_counter()
            path = paths[name][0]
            lookup = tables if name == "readmission" else None
            pop = collect(name, validated_rows(path, schema, lookup))
            expected = evidence["cohorts"][name]
            require(pop.source_size == expected["source"] and len(pop.labels) == expected["included"])
            require(np.bincount(pop.labels).tolist() == [expected["binary"][k] for k in ("0", "1")])
            stats, membership = reconcile(pop, assign(pop))
            if lookup:
                stats["patient_overlaps"] = patient_check(validated_rows(path, schema, tables), membership)
            results[name] = stats
            assignments[name] = membership
            durations[name] = round(time.perf_counter()-start, 3)
    finally:
        require(fingerprints(paths) == hashes)
    manifest = dict(version=VERSION, eligibility=eligibility.VERSION, source_sha256=hashes,
                    seed=SEED, algorithm="sklearn.StratifiedGroupKFold(7, shuffle=True)",
                    folds={"testing": [0], "validation": [1], "training": [2, 3, 4, 5, 6]},
                    nominal=TARGET, requested=dict(training=.70, validation=.15, testing=.15),
                    order="Original data rows, first eligible appearance numbers each group",
                    grouping="Schema v1.0 ordered numeric predictor JSON, literal ?, or exact readmission patient key",
                    digest="SHA-256 of source-order bytes 0 excluded, 1 train, 2 validation, 3 test",
                    python=platform.python_version(),
                    packages={p: version(p) for p in ("numpy", "scipy", "scikit-learn", "pandas",
                                                       "joblib", "threadpoolctl")},
                    studies=results)
    return manifest, assignments, durations


def verify_manifest(actual, expected):
    require(actual["version"] == VERSION and actual == expected)


def replay(root):
    from .ingestion import observe_access
    observe_access("replay")
    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    actual, assignments, durations = generate(root)
    verify_manifest(actual, frozen)
    return assignments, durations


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_root", type=Path)
    try:
        _, seconds = replay(parser.parse_args().data_root)
        print(json.dumps(dict(verified=VERSION, seconds=seconds)))
    except (ValueError, OSError, KeyError):
        sys.exit("Replay failed. Review source, environment and frozen policy.")
