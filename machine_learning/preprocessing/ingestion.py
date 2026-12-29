"""Strict local CSV streams. No inferred types, missing conversions or writes."""
import csv
from contextvars import ContextVar
from pathlib import Path

from machine_learning.data_audit import lookup, verify
from .schemas import manifest

# An optional local observer receives event names only, never paths or rows.
observer = ContextVar("source_observer", default=None)


def observe_access(event):
    callback = observer.get()
    if callback is not None:
        callback(event)


class SourceError(ValueError):
    """Safe, fixed diagnostic without record contents."""


def sources(root):
    paths = {}
    for name in ("diabetes", "heart-disease", "readmission"):
        meta = manifest(name)
        if name == "readmission":
            for item in meta["files"]:
                key = {"diabetic_data.csv": "readmission", "IDS_mapping.csv": "mapping"}[item["member"]]
                paths[key] = (
                    Path(root) / meta["external_directory"] / item["member"], item["sha256"])
        else:
            item = meta.get("csv", meta)
            paths["heart" if name == "heart-disease" else name] = (
                Path(root) / item["external_directory"] / item["filename"], item["sha256"])
    return paths


def fingerprints(paths):
    observe_access("full" if len(paths) == 4 else "selected")
    if "mapping" in paths:
        observe_access("mapping_hash")
    try:
        return {key: verify(path, digest) for key, (path, digest) in paths.items()}
    except (ValueError, OSError):
        raise SourceError("Source unavailable or checksum mismatch") from None


def mappings(path):
    observe_access("mapping")
    try:
        return lookup(path, manifest("readmission")["files"][1]["sections"])
    except (OSError, ValueError, csv.Error):
        raise SourceError("Invalid or missing mapping structure") from None


def rows(path, schema):
    """Yield immutable full-width tuples. Headerless sources keep row one."""
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, delimiter=",", quotechar='"', strict=True)
            if schema.header and next(reader, None) != list(schema.fields):
                raise SourceError("Missing or unordered source header")
            count = 0
            for row in reader:
                if len(row) != len(schema.fields):
                    raise SourceError("Malformed record width")
                count += 1
                yield tuple(row)
            if not count:
                raise SourceError("Empty source")
    except (OSError, UnicodeError, csv.Error):
        raise SourceError("Unavailable source or invalid CSV encoding or quoting") from None
