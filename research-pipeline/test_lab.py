"""Offline tests using a fake CLI, no external calls or research results."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAKE = """#!/usr/bin/env python3
from pathlib import Path
import re,sys
prompt=sys.stdin.read()
role=Path.cwd().name.split('-',1)[1]
if role=='audit':
    assert not list(Path('context').glob('*-execute/report.md'))
    assert list(Path('context').glob('*-execute/artifacts/output.csv'))
if role in ('execute','audit'):
    Path('artifacts/output.csv').write_text('fixture,0')
report='READY\\n'+'\\n'.join(h+'\\nFixture data for controller tests only.' for h in re.findall('^## .+$',prompt,re.M))
Path('report.md').write_text(report)
"""


class TestLab(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("lab.py", "topic.md"):
            shutil.copy(HERE / name, self.root)
        shutil.copytree(HERE / "roles", self.root / "roles")
        self.cli = self.root / "codex"
        self.cli.write_text(FAKE)
        self.cli.chmod(0o700)
        self.call("start")

    def call(self, *args, fail=False):
        proc = subprocess.run(
            [sys.executable, "lab.py", *args],
            cwd=self.root,
            env=dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ["PATH"]),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode != 0, fail, proc.stdout + proc.stderr)
        return proc.stdout

    def test_pipeline(self):
        t = "BR-001"
        self.assertIn("approve", self.call("run", t, "--steps", "10"))
        self.call("decide", t, "approve", "test only")
        self.assertIn("decide", self.call("run", t, "--steps", "10"))
        self.call("new", "BR-002", "test child", "--parent", t)
        self.call("decide", t, "write", "test only")
        self.assertIn("final", self.call("run", t, "--steps", "10"))
        self.call("decide", t, "finish", "local test")
        self.call("export", t)
        self.assertTrue(list(self.root.glob("exports/**/DRAFT.md")))
        self.assertFalse(list(self.root.glob("exports/**/*.csv")))
        self.assertIn("parent=BR-001", self.call("status"))

    def test_failed_attempt(self):
        self.cli.write_text("#!/bin/sh\nexit 1\n")
        self.assertIn("blocked", self.call("run", "BR-001"))
        self.call("decide", "BR-001", "retry", "retry test")
        self.assertIn("0003-scout", self.call("next", "BR-001"))

    def test_integrity(self):
        self.call("new", "BR-001", "overwrite", fail=True)
        self.call("decide", "BR-001", "approve", "skip plan", fail=True)
        (self.root / "threads/BR-001/0000/files/report.md").write_text("changed")
        self.call("status", fail=True)

    def test_manual(self):
        wd = self.root / "work/BR-001/0001-scout"
        f = wd / "report.md"
        f.write_text("READY\nNo headings and incomplete output that should fail.")
        self.call("submit", "BR-001", fail=True)
        f.write_text("BLOCKED\nNo sources available. Provide the papers for review.")
        self.assertIn("blocked", self.call("submit", "BR-001"))
        self.call("decide", "BR-001", "stop", "no evidence")

    def test_concern(self):
        self.cli.write_text(
            FAKE.replace(
                "Path('report.md').write_text(report)",
                "Path('report.md').write_text(report.replace('READY','CONCERN') if role=='referee' else report)",
            )
        )
        t = "BR-001"
        self.call("run", t, "--steps", "2")
        self.call("decide", t, "approve", "test")
        self.call("run", t, "--steps", "8")
        self.call("decide", t, "write", "skip concern", fail=True)
        self.call("decide", t, "stop", "unresolved")


if __name__ == "__main__":
    unittest.main()
