"""Run with python -m machine_learning.preprocessing.validation DATA_ROOT."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
import time

from machine_learning.data_audit import DOCS, scan
from .ingestion import SourceError, fingerprints, mappings, rows, sources
from .schemas import SCHEMAS

INTEGRAL = re.compile(r"([0-9]+)(?:\.0+)?")
DECIMAL = re.compile(r"[+-]?[0-9]+(?:\.[0-9]+)?")
CODE = re.compile(r"[EV]?[0-9]+(?:\.[0-9]+)?")
DIGITS = re.compile(r"[0-9]+")


def classify(rule, text, table=None):
    if text == "?":
        return "missing" if rule.missing else "unexpected"
    if not text or text != text.strip() or not text.isprintable():
        return "unexpected"
    kind = rule.kind
    if kind == "lookup":
        if table is None or text not in table:
            return "unexpected"
        return "unknown" if table[text] else "valid"
    if kind == "category":
        if text not in rule.domain:
            return "unexpected"
        return "unknown" if text == "Unknown/Invalid" else "valid"
    if kind in ("integer", "ordinal"):
        match = INTEGRAL.fullmatch(text)
        if not match or len(match[1]) > 100:
            return "unexpected"
        if rule.domain and int(match[1]) not in rule.domain:
            return "unexpected"
    elif kind == "decimal":
        if not DECIMAL.fullmatch(text):
            return "unexpected"
    elif kind in ("count", "identifier"):
        if not DIGITS.fullmatch(text):
            return "unexpected"
    elif kind == "diagnosis":
        if not CODE.fullmatch(text):
            return "unexpected"
    elif kind != "token":
        raise SourceError("Unsupported schema representation")
    return "valid"


def inspect_row(schema, row, tables):
    for key, rule, text in zip(schema.fields, schema.rules, row, strict=True):
        status = classify(rule, text, tables.get(key))
        if status != "valid":
            yield key, status


def validated_rows(path, schema, tables=None):
    """Local-only access. Use on fingerprinted inputs and consume to EOF."""
    from .ingestion import observe_access
    observe_access(schema.name)
    for row in rows(path, schema):
        for key, status in inspect_row(schema, row, tables or {}):
            if status == "unexpected":
                raise SourceError("Unexpected source representation in " + key)
        yield row


def read_study(root, name):
    """Verify source and associated dictionary around a local-only validated stream."""
    paths = sources(root)
    selected = {name: paths[name]}
    if name == "readmission":
        selected["mapping"] = paths["mapping"]
    fingerprints(selected)
    try:
        tables = mappings(paths["mapping"][0]) if "mapping" in selected else {}
        yield from validated_rows(paths[name][0], SCHEMAS[name], tables)
    finally:
        fingerprints(selected)


def observe(path, schema, tables):
    counts = {k: Counter() for k in ("missing", "unknown", "unexpected")}
    n = 0
    for row in rows(path, schema):
        n += 1
        for key, status in inspect_row(schema, row, tables):
            counts[status][key] += 1
    exceptions = sum(sum(group.values()) for group in counts.values())
    return dict(records=n, columns=len(schema.fields), schema_version=schema.version,
                valid_cells=n * len(schema.fields) - exceptions,
                manifest=schema.provenance, candidates=len(schema.candidates),
                **counts)


def validate(root):
    start = time.perf_counter()
    expected = json.loads((DOCS / "dataset-audit-summary.json").read_text("utf-8"))
    paths = sources(root)
    before = fingerprints(paths)
    results = {}
    try:
        tables = mappings(paths["mapping"][0])
        sizes = {k: len(v) for k, v in tables.items()}
        for name, schema in SCHEMAS.items():
            path = paths[name][0]
            reference = expected[name]
            current = tables if name == "readmission" else {}
            result = observe(path, schema, current)
            # Separate bounded-memory M01 pass for complete-record digests and grouping.
            audit = scan(path, list(schema.fields), schema.target, tuple(reference["targets"]),
                         header=schema.header, tables=current)
            checks = ("records", "columns", "missing", "markers", "malformed",
                      "targets", "unexpected_targets", "duplicate_excess", "literal_none",
                      "unknown_invalid", "incomplete_rows", "missing_cells")
            if current:
                checks += ("coded_unknown", "absent_from_lookup", "unique_patients",
                           "repeat_patients", "duplicate_encounters")
            result["mismatches"] = [k for k in checks if audit[k] != reference[k]]
            if result["records"] != audit["records"] or result["missing"] != Counter(audit["missing"]):
                result["mismatches"].append("reader_counts")
            result.update({k: audit[k] for k in checks if k not in result})
            results[name] = result
    finally:
        after = fingerprints(paths)
    ok = sizes == expected["lookup_sizes"] and all(
        not v["unexpected"] and not v["mismatches"] for v in results.values())
    return dict(reconciled=ok, datasets=results, mapping_sizes=sizes,
                before=before, after=after, seconds=round(time.perf_counter()-start, 4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_root", type=Path)
    try:
        report = validate(parser.parse_args().data_root)
    except SourceError as error:
        sys.exit(str(error))
    except (ValueError, OSError, KeyError):
        sys.exit("Validation failed. Check manifests and input structure.")
    print(json.dumps(report, indent=2))
    if not report["reconciled"]:
        sys.exit(1)
