"""Public register and rendering regressions. No network or browser required."""

import json
import re
import unittest
from unittest.mock import patch

from . import build


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((build.ROOT / "research/records.json").read_text())
        self.nodes = {n["id"]: n for n in self.data["threads"]}
        self.node = self.nodes["BR-001"]

    def invalid(self):
        with self.assertRaises(ValueError):
            build.validate(self.data)

    def test_duplicate_field(self):
        with self.assertRaises(ValueError):
            build.unique_keys([("id", "A-1"), ("id", "B-1")])

    def test_missing_id(self):
        self.node.pop("id")
        self.invalid()

    def test_duplicate_id_across_types(self):
        self.data["engineering"][0]["id"] = self.node["id"]
        self.invalid()

    def test_invalid_parent(self):
        self.node["parent"] = "BR-000"
        self.invalid()

    def test_parent_cycle(self):
        self.node["parent"] = "BR-002"
        self.invalid()

    def test_dependency_cycle(self):
        self.nodes["BR-002"]["depends"] = ["BR-003A"]
        build.validate(self.data)
        self.nodes["BR-003A"]["depends"] = ["BR-002"]
        self.invalid()

    def test_unrecognized_status(self):
        for status in ("workflow", "review", "outcome", "decision", "stage"):
            with self.subTest(status=status), patch.dict(self.node, {status: "DONE"}):
                self.invalid()

    def test_proposal_authority(self):
        self.nodes["BR-003B"]["decision"] = "AUTHORIZED"
        self.invalid()

    def test_missing_evidence(self):
        self.node["evidence"] = ["PLAN.md"]
        self.invalid()

    def test_broken_target(self):
        with self.assertRaisesRegex(ValueError, "Broken link"):
            build.committed(build.ROOT, "research/missing-file.md")

    def test_invalid_sources(self):
        for url in [
            "file:///private/example",
            "javascript:alert(0)",
            "https://localhost/test",
            "https://user:password@example.com/",
        ]:
            self.node["sources"] = {"Article": url}
            self.invalid()

    def test_private_data_and_markup(self):
        for text in [
            "~/run",
            "C:\\workspace",
            "work/BR-001",
            "%2fhome%2fexample",
            "participant_id",
            "api_key",
            "raw.mat",
            "user@example.org",
            "</script>",
        ]:
            with self.subTest(text=text):
                self.node["summary"] = text
                self.invalid()

    def test_unknown_export_fields(self):
        self.node["notes"] = "Unapproved"
        self.invalid()

    def test_mixed_targets(self):
        self.node["outcome"] = "REPRODUCED"
        with self.assertRaisesRegex(ValueError, "Mixed"):
            build.check_findings(
                self.node,
                {
                    "comparison": {
                        "slope": {"t": {"within": False}, "mean": {"within": True}}
                    }
                },
            )

    def test_paired_ruling(self):
        with self.assertRaisesRegex(ValueError, "paired"):
            build.check_findings(self.node, {"paired": {"decision": "inconclusive"}})

    def test_public_timeline_deduplication(self):
        line = "- 2026-12-25T00:00:01Z · BR-001 · 0011 strategy · READY"
        events = build.history([line, line + " · OMIT", "OTHER"], {"BR-001"})
        self.assertEqual(len(events), 1)
        self.assertNotIn("OMIT", str(events))
        with self.assertRaises(ValueError):
            build.history([line, line.replace("READY", "BLOCKED")], {"BR-001"})

    def test_public_snapshot(self):
        data = build.load()
        files = build.outputs(data)
        self.assertEqual(files, build.outputs(data))
        for name, text in files.items():
            self.assertEqual((build.ROOT / name).read_bytes(), text.encode(), name)
        embedded = re.search(
            r'<script id="records" type="application/json">(.*?)</script>',
            files["docs/index.html"],
        )
        self.assertEqual(json.loads(embedded[1]), {"repo": build.REPO, **data})
        root = next(n for n in data["threads"] if n["id"] == "BR-001")
        self.assertTrue(root["commits"]["PLAN.md"].startswith("940fa5c"))
        self.assertEqual(root["review"], "CONCERN")


if __name__ == "__main__":
    unittest.main()
