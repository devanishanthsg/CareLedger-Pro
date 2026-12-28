"""Fixed discharge-time research conditions and aggregate verification."""
from collections import Counter
import json
from time import perf_counter

from machine_learning.preprocessing import boundaries as m02
from machine_learning.preprocessing.validation import DIGITS
from .compatibility import digest, require_compatible
from .diabetes import overlap
from .schemas import Feature, Specification, check
from .transformations import vector


TASK = "readmission"
AGES = tuple(f"[{n}-{n + 10})" for n in range(0, 100, 10))
GLUCOSE = ("None", "Norm", ">200", ">300")
A1C = ("None", "Norm", ">7", ">8")


def specification(name):
    check(name in ("minimal", "expanded"))

    def categories(key, meaning, levels):
        return Feature(key, "category", meaning, "one_hot",
                       tuple(f"readmission.{key}.O.{v}" for v in levels), levels)

    def count(key, meaning):
        return Feature(key, "integer", meaning, "log1p", (f"readmission.{key}.L",))

    fields = [
        categories("age", "age band in years", AGES),
        count("number_outpatient", "outpatient visits in preceding year"),
        count("number_emergency", "emergency visits in preceding year"),
        count("number_inpatient", "inpatient visits in preceding year"),
    ]
    if name == "expanded":
        fields.extend((
            count("time_in_hospital", "days between admission and discharge"),
            count("num_lab_procedures", "laboratory tests during encounter"),
            count("num_procedures", "nonlaboratory procedures during encounter"),
            count("num_medications", "distinct generics administered during encounter"),
            categories("max_glu_serum", "serum glucose band, None unmeasured", GLUCOSE),
            categories("A1Cresult", "HbA1c percent band, None unmeasured", A1C),
        ))
    return Specification(TASK, "1" if name == "minimal" else "2", fields,
                         sum(len(f.outputs) for f in fields))


MINIMAL = specification("minimal")
EXPANDED = specification("expanded")


def transform(spec, selected):
    check(spec in (MINIMAL, EXPANDED))
    for field in spec.features:
        if field.kind == "integer":
            value = selected.get(field.name)
            check(type(value) is str and DIGITS.fullmatch(value))
            check(field.name != "time_in_hospital" or 1 <= int(value) <= 14)
    return vector(spec, selected)


def supervised(session, spec, partition):
    """Consume fully to complete the verified source and membership checks."""
    check(type(session) is m02.VerifiedPartitions and spec in (MINIMAL, EXPANDED))
    inputs = spec.inputs
    for values, label in session.supervised(session.binding(TASK), partition, inputs):
        yield transform(spec, dict(zip(inputs, values, strict=True))), label


def verify_session(session):
    binding = session.binding(TASK)
    frozen = json.loads(m02.partitioning.FROZEN.read_bytes())["studies"][TASK]
    check(binding.assignment_sha256 == frozen["assignment_sha256"])
    check(not any(frozen["patient_overlaps"].values()))
    report = dict(assignment=binding.assignment_sha256, eligible=frozen["eligible"],
                  excluded=frozen["excluded"], patients=frozen["groups"],
                  patient_overlaps=frozen["patient_overlaps"])
    for name, spec in (("minimal", MINIMAL), ("expanded", EXPANDED)):
        start = perf_counter()
        require_compatible(spec, specification(name))
        counts = {}
        patterns = {}
        for part in m02.PARTS:
            labels = Counter()
            patterns[part] = Counter()
            for result, label in supervised(session, spec, part):
                check(result.shape == (spec.dimension,) and result.dtype == spec.dtype)
                labels[label] += 1
                patterns[part][result.astype("<f4", copy=False).tobytes()] += 1
            stats = frozen["partitions"][part]
            check((labels[0], labels[1]) == (stats["negative"], stats["positive"]))
            check(min(labels[0], labels[1]) > 0 and labels.total() == stats["records"])
            counts[part] = dict(negative=labels[0], positive=labels[1],
                                total=labels.total(), patients=stats["groups"])
        total = sum(c.total() for c in patterns.values())
        check(total == frozen["eligible"])
        report[name] = dict(inputs=spec.inputs, source_count=len(spec.inputs),
                            outputs=spec.outputs, dimension=spec.dimension,
                            dtype=spec.dtype, sha256=digest(spec), records=counts,
                            total=total, invalid=0, nonfinite=0, missing_policy="reject",
                            unknown_policy="reject", overlap=overlap(patterns),
                            seconds=perf_counter() - start)
    return report


def verify(root):
    start = perf_counter()
    session = m02.VerifiedPartitions(root)
    elapsed = perf_counter() - start
    report = verify_session(session)
    report.update(session_seconds=elapsed, total_seconds=perf_counter() - start)
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    print(json.dumps(verify(parser.parse_args().root), indent=2))
