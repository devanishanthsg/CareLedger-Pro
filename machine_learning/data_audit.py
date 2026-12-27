"""Read-only M01 source audit. Only aggregate JSON goes to stdout."""
import argparse
import csv
import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs" / "m01"
SURVEY = (
    "Diabetes_012 HighBP HighChol CholCheck BMI Smoker Stroke HeartDiseaseorAttack "
    "PhysActivity Fruits Veggies HvyAlcoholConsump AnyHealthcare NoDocbcCost GenHlth "
    "MentHlth PhysHlth DiffWalk Sex Age Education Income"
).split()
MARKERS = {"", "?", "NA", "N/A", "NULL", "NaN"}
UNKNOWN_CODES = {"not available", "null", "not mapped", "unknown/invalid"}


def verify(path, expected):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != expected.lower() or not path.stat().st_size:
        raise ValueError("Source integrity failure")
    return digest


def lookup(path, sections):
    tables = {}
    current = None
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.reader(stream, strict=True):
            if not any(row):
                continue
            if len(row) != 2:
                raise ValueError("Invalid lookup width")
            code, description = (x.strip() for x in row)
            if code in sections and description == "description":
                if code in tables:
                    raise ValueError("Repeated section")
                current = tables[code] = {}
            elif current is None or not code.isdecimal() or code in current:
                raise ValueError("Invalid lookup code")
            else:
                current[code] = description.lower() in UNKNOWN_CODES
    if list(tables) != sections or not all(tables.values()):
        raise ValueError("Incomplete mapping")
    return tables


def scan(path, fields, target, labels, *, header=True, tables=None):
    """Track full parsed records by SHA-256. Never serialize source keys."""
    tables = tables or {}
    indexes = {name: fields.index(name) for name in tables}
    y = fields.index(target)
    groups = Counter()
    encounters, seen = set(), set()
    missing = Counter(dict.fromkeys(fields, 0))
    markers, none, unknown = Counter(), Counter(), Counter()
    coded = Counter(dict.fromkeys(tables, 0))
    unmapped = coded.copy()
    counts = Counter(dict.fromkeys(labels, 0))
    rows = malformed = duplicates = unexpected = repeated = incomplete = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if header and next(reader, None) != fields:
            raise ValueError("Header mismatch")
        for row in reader:
            rows += 1
            if len(row) != len(fields):
                malformed += 1
                continue
            fingerprint = hashlib.sha256(repr(row).encode()).digest()
            duplicates += fingerprint in seen
            seen.add(fingerprint)
            has_gap = False
            for field, value in zip(fields, row):
                token = value.strip()
                if token in MARKERS:
                    missing[field] += 1
                    markers[token or "blank"] += 1
                    has_gap = True
                elif token == "None":
                    none[field] += 1
                elif token == "Unknown/Invalid":
                    unknown[field] += 1
            incomplete += has_gap
            if row[y] in counts:
                counts[row[y]] += 1
            else:
                unexpected += 1
            for name, i in indexes.items():
                code = row[i].strip()
                if code not in MARKERS:
                    if code in tables[name]:
                        coded[name] += tables[name][code]
                    else:
                        unmapped[name] += 1
            if tables:
                encounter, patient = row[:2]
                if patient.strip() not in MARKERS:
                    groups[patient] += 1
                if encounter.strip() not in MARKERS:
                    repeated += encounter in encounters
                    encounters.add(encounter)
    valid = rows - malformed
    if not valid:
        raise ValueError("No valid records")
    result = dict(records=rows, columns=len(fields), header=header, valid_width=valid,
                  malformed=malformed, duplicate_excess=duplicates, missing=missing,
                  missing_cells=sum(missing.values()), incomplete_rows=incomplete,
                  markers=markers, literal_none=none, unknown_invalid=unknown,
                  targets=counts, unexpected_targets=unexpected,
                  percentages={k: round(100*v/valid, 4) for k, v in counts.items()})
    if tables:
        result.update(unique_patients=len(groups), repeat_patients=sum(
            n > 1 for n in groups.values()), duplicate_encounters=repeated,
            coded_unknown=coded, absent_from_lookup=unmapped)
    return result


def audit(root):
    start = time.perf_counter()

    def manifest(name):
        path = DOCS / (name + "-acquisition-manifest.json")
        return json.loads(path.read_text(encoding="utf-8"))

    d, h, r = map(manifest, ("diabetes", "heart-disease", "readmission"))
    sources = [(root / m["external_directory"] / m["filename"], m["sha256"])
               for m in (d["csv"], h)]
    sources.extend((root / r["external_directory"] / f["member"], f["sha256"])
                   for f in r["files"])

    def hashes():
        return {p.name: verify(p, digest) for p, digest in sources}

    before = hashes()
    (dp, _), (hp, _), (rp, _), (mp, _) = sources
    main, mapping = r["files"]
    tables = lookup(mp, mapping["sections"])
    survey = scan(dp, SURVEY, "Diabetes_012", ("0.0", "1.0", "2.0"))
    heart = scan(hp, h["metadata_order"], "num", tuple("01234"), header=False)
    readmit = scan(rp, main["ordered_header"].split(","), "readmitted",
                   ("<30", ">30", "NO"), tables=tables)
    survey["prospective_0_vs_2"] = sum(survey["targets"][k] for k in ("0.0", "2.0"))
    heart["prospective_binary"] = {"0": heart["targets"]["0"],
                                   "1-4": sum(heart["targets"][k] for k in "1234")}
    for stats, expected, width in ((survey, d["published_records"], 22),
                                   (heart, h["published_records"], 14),
                                   (readmit, r["published"]["encounters"], 50)):
        stats["published_records"] = expected
        stats["dimensions_match"] = stats["records"] == expected and stats["columns"] == width
    after = hashes()
    return dict(diabetes=survey, heart=heart, readmission=readmit,
                lookup_sizes={k: len(v) for k, v in tables.items()},
                sha256_before=before, sha256_after=after,
                seconds=round(time.perf_counter()-start, 4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_root", type=Path, help="External directory containing raw/")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.data_root), indent=2))
    except (ValueError, OSError, csv.Error, KeyError, IndexError):
        sys.exit("Audit stopped. Check source access, integrity and schema locally.")
