"""Offline consistency tests for the published review record."""
import csv
import re
import unittest
from collections import Counter
from html.parser import HTMLParser
from unittest.mock import patch

import render
import verify


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if "id" in props:
            self.ids.append(props["id"])
        if "href" in props:
            self.hrefs.append(props["href"])
        if tag == "script":
            assert "src" not in props


class PublicRecord(unittest.TestCase):
    def test_csv_round_trip(self):
        with (verify.HERE / "EVIDENCE-MATRIX.csv").open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        for row in rows:
            row["year"] = int(row["year"])
        self.assertEqual(rows, verify.read("EVIDENCE-MATRIX.json"))

    def test_cited_ids_and_local_markdown_links(self):
        ids = set(verify.read("SOURCES.json"))
        for file in verify.HERE.glob("*.md"):
            text = file.read_text(encoding="utf-8")
            for key in re.findall(r"\bS\d{2}\b", text):
                self.assertIn(key, ids)
            for href in re.findall(r"\]\(([^)]+)\)", text):
                if not href.startswith(("https:", "#")):
                    self.assertTrue((verify.HERE / href.split("#")[0]).is_file(), href)

    def test_report_and_anchors(self):
        render.main(True)
        parser = Links()
        parser.feed((verify.HERE / "report.html").read_text(encoding="utf-8"))
        self.assertEqual(len(set(parser.ids)), len(parser.ids))
        self.assertTrue(set(verify.read("SOURCES.json")).issubset(parser.ids))
        for url in parser.hrefs:
            if url.startswith("#"):
                self.assertIn(url[1:], parser.ids)
        for row in verify.read("EVIDENCE-MATRIX.json"):
            self.assertIn(row["url"], parser.hrefs)

    def test_scope(self):
        rows = verify.read("EVIDENCE-MATRIX.json")
        depth = Counter(r["verification"] for r in rows if "RQ11" in r["rq"].split())
        self.assertEqual(depth, {"methods and results": 26, "abstract": 32})
        self.assertEqual(len(rows), 72)
        self.assertEqual(rows[5]["verification"], "abstract")

    def test_duplicate_rejected(self):
        rows = verify.read("EVIDENCE-MATRIX.json")
        rows[1]["title"] = rows[0]["title"].upper()
        original = verify.read
        with patch.object(verify, "read", side_effect=lambda n: rows if n == "EVIDENCE-MATRIX.json" else original(n)):
            with self.assertRaisesRegex(ValueError, "S02"):
                verify.verify()
