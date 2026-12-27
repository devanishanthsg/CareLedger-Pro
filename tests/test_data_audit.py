"""Synthetic nonclinical tokens only. No project data is accessed."""
import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from machine_learning.data_audit import lookup, scan, verify


class AuditTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "synthetic.csv"

    def write(self, text):
        self.path.write_text(text, encoding="utf-8")

    def run_scan(self, text, header=True):
        self.write(text)
        return scan(self.path, ["item", "flag"], "flag", ("A", "B"), header=header)

    def test_header(self):
        self.assertEqual(self.run_scan('item,flag\n"a,b",A\n')['valid_width'], 1)

    def test_order(self):
        with self.assertRaises(ValueError):
            self.run_scan("flag,item\nA,a")

    def test_headerless(self):
        self.assertEqual(self.run_scan("a,A\nb,B", False)["records"], 2)

    def test_width(self):
        r = self.run_scan("a,A\nb\nc,B,c", False)
        self.assertEqual((r["malformed"], r["valid_width"]), (2, 1))

    def test_quote_error(self):
        with self.assertRaises(csv.Error):
            self.run_scan('a,A\n"unfinished', False)

    def test_markers(self):
        r = self.run_scan("?,A\n,B\nNULL,A", False)
        self.assertEqual(r["missing"]["item"], 3)

    def test_none_is_category(self):
        r = self.run_scan("None,A", False)
        self.assertEqual((r["missing_cells"], r["literal_none"]["item"]), (0, 1))

    def test_duplicate_excess(self):
        r = self.run_scan("a,A\na,A\na,A\na,B", False)
        self.assertEqual(r["duplicate_excess"], 2)

    def test_targets(self):
        r = self.run_scan("a,A\nb,B\nc,B", False)
        self.assertEqual(r["targets"], {"A": 1, "B": 2})
        self.assertEqual(r["percentages"]["B"], 66.6667)

    def test_unexpected_private(self):
        r = self.run_scan("a,hidden", False)
        self.assertEqual(r["unexpected_targets"], 1)
        self.assertNotIn("hidden", json.dumps(r))

    def test_grouping_json(self):
        self.write("event,group,flag\nx,alpha,A\ny,alpha,B\ny,beta,A\n?, ?,A")
        r = scan(self.path, ["event", "group", "flag"], "flag", ("A", "B"),
                 tables={"flag": {"A": False, "B": True}})
        self.assertEqual((r["unique_patients"], r["repeat_patients"],
                          r["duplicate_encounters"]), (2, 1, 1))
        self.assertEqual(r["coded_unknown"]["flag"], 1)
        self.assertNotIn("alpha", json.dumps(r))
        self.assertEqual(json.loads(json.dumps(r))["missing"]["event"], 1)

    def test_mapping(self):
        self.write('kind,description\n1,"x,y"\n,\nmode,description\n2,Not Mapped')
        self.assertEqual(lookup(self.path, ["kind", "mode"]),
                         {"kind": {"1": False}, "mode": {"2": True}})

    def test_preservation(self):
        self.write("a,A")
        digest = hashlib.sha256(self.path.read_bytes()).hexdigest()
        scan(self.path, ["item", "flag"], "flag", ("A",), header=False)
        self.assertEqual(verify(self.path, digest.upper()), digest)

    def test_bad_hash(self):
        self.write("x")
        with self.assertRaises(ValueError):
            verify(self.path, "0" * 64)

    def test_empty(self):
        for text in ("", "item,flag\n"):
            with self.assertRaises(ValueError):
                self.run_scan(text)

    def test_absent(self):
        with self.assertRaises(FileNotFoundError):
            verify(self.path, "")
