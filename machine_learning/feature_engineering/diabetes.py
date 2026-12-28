"""Reported survey status. Fixed source encodings and aggregate-only audit."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from time import perf_counter

from machine_learning.preprocessing import boundaries as m02
from machine_learning.preprocessing.eligibility import decide
from machine_learning.preprocessing.validation import INTEGRAL
from .compatibility import digest, require_compatible
from .schemas import Feature, Specification, check
from .transformations import vector


TASK = "diabetes"
AGE = tuple(map(str, range(1, 14)))
FLAGS = (
    ("Sex", "Survey sex: 0 female, 1 male"),
    ("Smoker", "At least 100 cigarettes lifetime"),
    ("PhysActivity", "Non-work physical activity in past 30 days"),
    ("Fruits", "Fruit at least once per day"),
    ("Veggies", "Vegetables at least once per day"),
    ("HvyAlcoholConsump", "BRFSS 2015 heavy drinking indicator"),
)


def specification(name):
    check(name in ("minimal", "expanded"))
    fields = [
        Feature("BMI", "integer", "Rounded kg/m²", "log1p", ("diabetes.BMI.L",)),
        Feature("Age", "category", "BRFSS 2015 _AGEG5YR bands", "one_hot",
                tuple("diabetes.Age.O." + level for level in AGE), AGE),
    ]
    if name == "expanded":
        fields.extend(Feature(key, "category", meaning, "binary",
                              (f"diabetes.{key}.B",), ("0", "1")) for key, meaning in FLAGS)
    return Specification(TASK, "1" if name == "minimal" else "2", fields,
                         sum(len(field.outputs) for field in fields))


MINIMAL = specification("minimal")
EXPANDED = specification("expanded")


def _code(value):
    # Match the M02 integral CSV grammar, including the publisher's .0 spelling.
    check(type(value) is str)
    match = INTEGRAL.fullmatch(value)
    check(match and len(match[1]) <= 100)
    return str(int(match[1]))


def transform(spec, selected):
    check(spec in (MINIMAL, EXPANDED) and set(selected) == set(spec.inputs))
    return vector(spec, {key: _code(value) for key, value in selected.items()})


def _observations(session, partitions, inputs):
    """Single source-order join on M02's verified immutable membership bytes."""
    check(type(session) is m02.VerifiedPartitions)
    binding = session.binding(TASK)
    session._check(binding)
    tags = session._tags[TASK]
    check(sha256(tags).hexdigest() == binding.assignment_sha256)
    schema = m02.SCHEMAS[TASK]
    check(set(inputs) <= {item[0] for item in binding.features})
    indices = [(key, schema.fields.index(key)) for key in inputs]
    target = schema.fields.index(schema.target)
    counts = Counter()
    for tag, row in zip(tags, m02.read_study(session._root, TASK), strict=True):
        label = decide(TASK, row[target]).binary
        check((tag == 0) == (label is None) and tag <= len(m02.PARTS))
        if tag:
            part = m02.PARTS[tag - 1]
            counts[part] += 1
            if part in partitions:
                yield part, {key: row[i] for key, i in indices}, label
    check(tuple(counts[p] for p in m02.PARTS) == binding.counts)
    session._check(binding)


def supervised(session, spec, partition):
    """Yield (float32 vector, binary label). Exhaust before accepting results."""
    check(partition in m02.PARTS and spec in (MINIMAL, EXPANDED))
    for _, selected, label in _observations(session, (partition,), spec.inputs):
        yield transform(spec, selected), label


def overlap(counters):
    summary = {"unique": {p: len(counters[p]) for p in m02.PARTS}}
    for a, b in combinations(m02.PARTS, 2):
        common = counters[a].keys() & counters[b].keys()
        hits = sum(counters[b][key] for key in common)
        summary[a + "_" + b] = dict(shared=len(common), later_hits=hits,
                                     later_fraction=hits / counters[b].total())
    return summary


def verify(root):
    start = perf_counter()
    session = m02.VerifiedPartitions(root)
    binding = session.binding(TASK)
    frozen = json.loads(m02.partitioning.FROZEN.read_bytes())["studies"][TASK]
    report = dict(session_seconds=perf_counter() - start, assignment=binding.assignment_sha256)
    labels = {part: Counter() for part in m02.PARTS}
    specs = {"minimal": MINIMAL, "expanded": EXPANDED}
    patterns = {name: {part: Counter() for part in m02.PARTS} for name in specs}
    seconds = Counter()
    for part, selected, label in _observations(session, m02.PARTS, EXPANDED.inputs):
        labels[part][label] += 1
        for name, spec in specs.items():
            tick = perf_counter()
            result = transform(spec, {k: selected[k] for k in spec.inputs})
            check(result.shape == (spec.dimension,) and result.dtype == spec.dtype)
            patterns[name][part][result.astype("<f4", copy=False).tobytes()] += 1
            seconds[name] += perf_counter() - tick
    for part, counts in labels.items():
        expected = frozen["partitions"][part]
        check((counts[0], counts[1]) == (expected["negative"], expected["positive"]))
        report[part] = dict(negative=counts[0], positive=counts[1])
    for name, spec in specs.items():
        require_compatible(spec, specification(name))
        totals = {p: patterns[name][p].total() for p in m02.PARTS}
        check(tuple(totals.values()) == binding.counts)
        report[name] = dict(inputs=spec.inputs, source_count=len(spec.inputs),
                            outputs=spec.outputs, dimension=spec.dimension, dtype=spec.dtype,
                            sha256=digest(spec), records=totals, total=sum(totals.values()),
                            invalid=0, nonfinite=0, missing_policy="reject",
                            transform_and_count_seconds=seconds[name],
                            overlap=overlap(patterns[name]))
    report["total_seconds"] = perf_counter() - start
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    print(json.dumps(verify(parser.parse_args().root), indent=2))
