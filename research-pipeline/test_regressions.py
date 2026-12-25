"""Regression cases for the queue. No real CLI or participant data."""

import json
import re
import unittest
from unittest.mock import patch

import test_lab


class TestHandoff(unittest.TestCase):
    call = test_lab.TestLab.call

    def setUp(self):
        test_lab.TestLab.setUp(self)
        self.wd = self.root / "work/BR-001/0001-scout"
        self.report = self.wd / "report.md"
        self.report_text = "READY\n" + "\n".join(
            h + "\nController fixture only."
            for h in re.findall("^## .+$", (self.wd / "TASK.md").read_text(), re.M)
        )

    def test_latest_metadata(self):
        event = self.root / "threads/BR-001/0000/event.json"
        data = json.loads(event.read_text())
        data["next"] = "execute"
        event.write_text(json.dumps(data))
        self.call("status", fail=True)

    def test_prompt_prefix(self):
        task = self.wd / "TASK.md"
        task.write_text("Modified prefix\n" + task.read_text())
        self.report.write_text(self.report_text)
        self.call("submit", "BR-001", fail=True)
        self.call("run", "BR-001", fail=True)
        self.assertFalse((self.wd / "runtime.json").exists())

    def test_empty_or_duplicate_heading(self):
        self.report.write_text(self.report_text + "\n## Interest\nOther text here.")
        self.call("submit", "BR-001", fail=True)
        self.report.write_text(
            self.report_text.replace(
                "READY", "READY\nSee ## Interest for details."
            ).replace("Controller fixture only.", "", 1)
        )
        self.call("submit", "BR-001", fail=True)

    def test_linked_artifact_root(self):
        (self.wd / "artifacts").rmdir()
        (self.wd / "artifacts").symlink_to(
            self.root / "roles", target_is_directory=True
        )
        self.report.write_text(self.report_text)
        self.call("submit", "BR-001", fail=True)

    def test_changed_context_during_cli(self):
        self.cli.write_text(
            test_lab.FAKE
            + "\nnext(Path('context').glob('*/report.md')).write_text('changed')\n"
        )
        self.assertIn("blocked", self.call("run", "BR-001"))
        self.assertTrue(self.report.exists())
        self.call("decide", "BR-001", "retry", "Inspect previous attempt")
        self.assertIn("0003-scout", self.call("next", "BR-001"))

    def test_avoid_overwriting_partial_logs(self):
        partial = self.wd / "report.stderr"
        partial.write_text("interrupted")
        self.call("run", "BR-001", fail=True)
        self.assertEqual(partial.read_text(), "interrupted")
        self.assertFalse((self.wd / "report.stdout").exists())

    def test_subscription_command(self):
        self.cli.write_text(
            test_lab.FAKE
            + """
import os
assert 'OPENAI_API_KEY' not in os.environ and 'CODEX_API_KEY' not in os.environ
assert '--ignore-user-config' in sys.argv and 'forced_login_method="chatgpt"' in sys.argv
assert '--ephemeral' in sys.argv and 'read-only' in sys.argv
assert sys.argv[sys.argv.index('--model')+1]=='fixture'
"""
        )
        with patch.dict(
            "os.environ", OPENAI_API_KEY="fixture", CODEX_API_KEY="fixture"
        ):
            self.assertIn(
                "READY",
                self.call(
                    "run", "BR-001", "--codex", str(self.cli), "--model", "fixture"
                ),
            )

    def test_audit_hides_failed_narrative(self):
        t = "BR-001"
        self.call("run", t, "--steps", "2")
        self.call("decide", t, "approve", "test only")
        self.call("next", t)
        report = self.root / "work/BR-001/0004-execute/report.md"
        report.write_text("BLOCKED\nThis narrative must stay out of the audit context.")
        self.call("submit", t)
        self.call("decide", t, "retry", "test only")
        self.assertIn("audit / READY", self.call("run", t, "--steps", "2"))

    def test_complete_manual_handoff(self):
        self.report.write_text(self.report_text)
        self.assertIn("plan", self.call("submit", "BR-001"))
        self.assertIn("next=plan", self.call("status"))
        self.call("export", "BR-001")
        self.call("export", "BR-001", fail=True)
