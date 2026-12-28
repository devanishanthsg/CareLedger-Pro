"""Stream the Task 03 readers. Only cohort totals leave the process."""
import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import sys
from types import MappingProxyType

from machine_learning.data_audit import DOCS
from .ingestion import SourceError, fingerprints, mappings, sources
from .outcomes import LABELS, outcome
from .schemas import SCHEMAS
from .validation import validated_rows

VERSION = "M02-04.1"
DISPOSITION = "discharge_disposition_id"
# Bind these decisions to the reviewed descriptions, even if a manifest changes.
LOOKUP_SHA = "f1bb82b471cb34649352597572c9b1fb00bd27f77b9f5a22a03dc3eb1039749e"
POLICY = MappingProxyType({
    **dict.fromkeys("1 3 4 6 7 8 16 17 22 24".split(), None),
    **dict.fromkeys("11 19 20 21".split(), "death"),
    **dict.fromkeys(("13", "14"), "hospice"),
    **dict.fromkeys(("2", "29"), "acute_transfer"),
    **dict.fromkeys(("18", "25", "26"), "unknown"),
    **dict.fromkeys("5 9 10 12 15 23 27 28 30".split(), "unresolved"),
})


def check_mapping(table):
    if set(table) != set(POLICY) or any(
        table[k] is not (reason == "unknown") for k, reason in POLICY.items()
    ):
        raise SourceError("Disposition dictionary differs from reviewed policy")


@dataclass(frozen=True)
class Decision:
    binary: int | None
    reason: str | None


def decide(study, token, disposition=None):
    label = outcome(study, token)  # validate even when the discharge is excluded
    if study == "readmission":
        if not isinstance(disposition, str) or disposition not in POLICY:
            raise SourceError("Unrecognized disposition")
        reason = POLICY[disposition]
    elif disposition is not None:
        raise SourceError("Unexpected disposition argument")
    else:
        reason = "prediabetes" if label is None else None
    return Decision(label if reason is None else None, reason)


def summarize(study, records):
    schema = SCHEMAS[study]
    y = schema.fields.index(schema.target)
    d = schema.fields.index(DISPOSITION) if study == "readmission" else None
    original = Counter(dict.fromkeys(LABELS[study], 0))
    included_labels = original.copy()
    reasons = Counter()
    codes = Counter()
    binary = {"0": 0, "1": 0}
    total = 0
    for row in records:
        if not isinstance(row, tuple) or len(row) != len(schema.fields):
            raise SourceError("Invalid input structure")
        token = row[y]
        code = row[d] if d is not None else None
        decision = decide(study, token, code)
        if token not in original:
            raise SourceError("Noncanonical source label")
        total += 1
        original[token] += 1
        if d is not None:
            codes[code] += 1
        if decision.reason is None:
            included_labels[token] += 1
            binary[str(decision.binary)] += 1
        else:
            reasons[decision.reason] += 1
    included = sum(included_labels.values())
    excluded = sum(reasons.values())
    if not total or total != included + excluded or included != sum(binary.values()):
        raise SourceError("Cohort reconciliation failed")
    result = dict(source=total, original=original, included=included,
                  retained_original=included_labels, binary=binary,
                  excluded=excluded, reasons=reasons)
    if d is not None:
        if sum(codes.values()) != total or sum(codes[k] for k in POLICY if not POLICY[k]) != included:
            raise SourceError("Disposition reconciliation failed")
        result["dispositions"] = {k: dict(count=codes[k], reason=POLICY[k])
                                  for k in sorted(POLICY, key=int)}
    return result


def run(root):
    paths = sources(root)
    before = fingerprints(paths)
    if before["mapping"] != LOOKUP_SHA:
        raise SourceError("Mapping revision requires policy review")
    audit = json.loads((DOCS / "dataset-audit-summary.json").read_text(encoding="utf-8"))
    cohorts = {}
    try:
        tables = mappings(paths["mapping"][0])
        check_mapping(tables[DISPOSITION])
        for name, schema in SCHEMAS.items():
            reader = validated_rows(paths[name][0], schema, tables if name == "readmission" else None)
            stats = summarize(name, reader)
            if stats["source"] != audit[name]["records"] or dict(stats["original"]) != audit[name]["targets"]:
                raise SourceError("Outcome totals differ from M01")
            cohorts[name] = stats
    finally:
        after = fingerprints(paths)
    if before != after:
        raise SourceError("Source digest changed")
    return dict(policy=VERSION, review="pending", sha256=before, cohorts=cohorts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_root", type=Path)
    try:
        print(json.dumps(run(parser.parse_args().data_root), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError):
        sys.exit("Eligibility stopped. Verify integrity, schema, lookup and outcome totals.")
