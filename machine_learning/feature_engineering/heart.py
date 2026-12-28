"""Cleveland status at intake or after non-invasive workup."""
from collections import Counter
import json
from time import perf_counter

from machine_learning.preprocessing import boundaries as m02
from machine_learning.preprocessing.validation import DECIMAL, INTEGRAL
from . import diabetes
from .compatibility import digest, require_compatible
from .schemas import Feature, check, Specification
from .transformations import vector


TASK = "heart"


def specification(name):
    check(name in ("minimal", "expanded"))

    def numeric(key, units):
        return Feature(key, "integer", units, "log1p", (f"heart.{key}.L",))

    def category(key, meaning, levels=("0", "1")):
        if len(levels) == 2:
            return Feature(key, "category", meaning, "binary", (f"heart.{key}.B",), levels)
        return Feature(key, "category", meaning, "one_hot",
                       tuple(f"heart.{key}.O.{level}" for level in levels), levels)

    fields = [
        numeric("age", "years"),
        category("cp", "typical angina, atypical angina, non-anginal, asymptomatic",
                 ("1", "2", "3", "4")),
        numeric("trestbps", "resting mmHg on admission"),
    ]
    if name == "expanded":
        fields.extend((
            category("sex", "0 female, 1 male"),
            numeric("chol", "serum mg/dL"),
            category("fbs", "fasting blood sugar above 120 mg/dL"),
            category("restecg", "normal, ST-T abnormality, LV hypertrophy", ("0", "1", "2")),
            numeric("thalach", "peak beats/min"),
            category("exang", "exercise-induced angina"),
            Feature("oldpeak", "real", "exercise ST depression relative to rest, source scale",
                    "identity", ("heart.oldpeak.I",)),
            category("slope", "upsloping, flat, downsloping", ("1", "2", "3")),
        ))
    return Specification(TASK, "1" if name == "minimal" else "2", fields,
                         sum(len(f.outputs) for f in fields))


MINIMAL = specification("minimal")
EXPANDED = specification("expanded")


def transform(spec, selected):
    check(spec in (MINIMAL, EXPANDED) and set(selected) == set(spec.inputs))
    prepared = {}
    for key, value in selected.items():
        check(type(value) is str)
        if key == "oldpeak":
            check(DECIMAL.fullmatch(value))
            prepared[key] = value
        else:
            match = INTEGRAL.fullmatch(value)
            check(match and len(match[1]) <= 100)
            prepared[key] = str(int(match[1]))
    return vector(spec, prepared)


def supervised(session, spec, partition):
    check(type(session) is m02.VerifiedPartitions and spec in (MINIMAL, EXPANDED))
    inputs = spec.inputs
    for values, label in session.supervised(session.binding(TASK), partition, inputs):
        yield transform(spec, dict(zip(inputs, values, strict=True))), label


def verify_heart(session):
    binding = session.binding(TASK)
    frozen = json.loads(m02.partitioning.FROZEN.read_bytes())["studies"][TASK]
    report = {"assignment": binding.assignment_sha256}
    for name, spec in (("minimal", MINIMAL), ("expanded", EXPANDED)):
        start = perf_counter()
        require_compatible(spec, specification(name))
        patterns = {}
        counts = {}
        for part in m02.PARTS:
            patterns[part] = Counter()
            labels = Counter()
            for result, label in supervised(session, spec, part):
                check(result.shape == (spec.dimension,) and result.dtype == spec.dtype)
                patterns[part][result.astype("<f4", copy=False).tobytes()] += 1
                labels[label] += 1
            stats = frozen["partitions"][part]
            check((labels[0], labels[1]) == (stats["negative"], stats["positive"]))
            counts[part] = dict(negative=labels[0], positive=labels[1], total=labels.total())
        report[name] = dict(inputs=spec.inputs, outputs=spec.outputs, dimension=spec.dimension,
                            dtype=spec.dtype, sha256=digest(spec), records=counts,
                            total=sum(c.total() for c in patterns.values()), invalid=0,
                            nonfinite=0, overlap=diabetes.overlap(patterns),
                            seconds=perf_counter() - start)
    return report


def verify(root):
    start = perf_counter()
    session = m02.VerifiedPartitions(root)
    report = dict(session_seconds=perf_counter() - start)
    report["heart"] = verify_heart(session)
    report["diabetes"] = diabetes.verify(None, session=session)
    report["total_seconds"] = perf_counter() - start
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    print(json.dumps(verify(parser.parse_args().root), indent=2))
