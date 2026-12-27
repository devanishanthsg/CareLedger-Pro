"""Small synthetic fixtures. No original data access."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from machine_learning.preprocessing.ingestion import (
    SourceError, fingerprints, mappings, rows, sources,
)
from machine_learning.preprocessing.schemas import Field, Schema, SCHEMAS
from machine_learning.preprocessing.validation import observe, validated_rows


class ReaderTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "fixture.csv"
        self.schema = Schema("diabetes", ("item", "flag"),
                             (Field("token"), Field("category", ("A", "B"))), "flag")

    def read(self, text):
        self.path.write_text(text, encoding="utf-8")
        return list(rows(self.path, self.schema))

    def test_header(self):
        self.assertEqual(self.read('item,flag\n"a,b",A'), [("a,b", "A")])

    def test_headerless(self):
        self.path.write_text(",".join(["x"] * 14))
        self.assertEqual(len(list(rows(self.path, SCHEMAS["heart"]))), 1)

    def test_order(self):
        with self.assertRaises(SourceError):
            self.read("flag,item\nA,x")

    def test_missing_column(self):
        with self.assertRaises(SourceError):
            self.read("item\nx")

    def test_extra_column(self):
        with self.assertRaises(SourceError):
            self.read("item,flag,more\nx,A,y")

    def test_width(self):
        for line in ("x", "x,A,z"):
            with self.assertRaisesRegex(SourceError, "width"):
                self.read("item,flag\n" + line)

    def test_bad_quote(self):
        with self.assertRaises(SourceError):
            self.read('item,flag\n"bad')

    def test_empty(self):
        for text in ("", "item,flag\n"):
            with self.assertRaises(SourceError):
                self.read(text)

    def test_missing_file(self):
        with self.assertRaises(SourceError):
            list(rows(self.path, self.schema))

    def test_configurable_root(self):
        files = sources(self.path.parent)
        self.assertEqual(len(files), 4)
        self.assertTrue(all(p.is_relative_to(self.path.parent) for p, _ in files.values()))

    def test_checksum_failure(self):
        self.read("item,flag\nx,A")
        with self.assertRaises(SourceError):
            fingerprints({"example": (self.path, "0"*64)})

    def test_read_only(self):
        raw = b"item,flag\nx,A\nx,A"
        self.path.write_bytes(raw)
        expected = {"fixture": (self.path, hashlib.sha256(raw).hexdigest())}
        before = fingerprints(expected)
        self.assertEqual(len(list(validated_rows(self.path, self.schema))), 2)
        self.assertEqual(before, fingerprints(expected))

    def test_aggregate_errors(self):
        self.read("item,flag\nx,hidden\ny,hidden")
        stats = observe(self.path, self.schema, {})
        self.assertEqual(stats["unexpected"], {"flag": 2})
        self.assertNotIn("hidden", json.dumps(stats))
        with self.assertRaises(SourceError) as caught:
            list(validated_rows(self.path, self.schema))
        self.assertNotIn("hidden", str(caught.exception))

    def test_mapping_sections(self):
        keys = ["admission_type_id", "discharge_disposition_id", "admission_source_id"]
        self.path.write_text("\n,\n".join(k + ",description\n1,Not Mapped" for k in keys))
        self.assertEqual(mappings(self.path), {k: {"1": True} for k in keys})

    def test_missing_section(self):
        self.path.write_text("admission_type_id,description\n1,Example")
        with self.assertRaises(SourceError):
            mappings(self.path)
