"""BR-002 checks. The archive tests do not refit every control. Use verify.py for that."""

import hashlib
import json
import os
from pathlib import Path
import unittest

import numpy as np
from scipy import stats

import sensitivity as s


class MathChecks(unittest.TestCase):
    def test_decision_strict_boundaries(self):
        for interval, expected in [
            ((0.071, 0.09), "material inflation"),
            ((-0.09, -0.071), "material attenuation"),
            ((-0.061, 0.06), "practical stability"),
            ((0.07, 0.09), "inconclusive"),
            ((-0.07, 0.06), "inconclusive"),
            ((-0.1, 0.1), "inconclusive"),
        ]:
            self.assertEqual(s.decision(interval), expected)

    def test_paired_denominator(self):
        a, b = np.array([1.0, -2, 3, 4]), np.array([2.0, -2, 2, 2])
        row = s.paired(a, b)
        self.assertAlmostEqual(row["t"], stats.ttest_rel(a, b).statistic)
        self.assertEqual(row["mean"], 0.5)
        self.assertEqual(row["percent_of_B"], 50.0)
        self.assertAlmostEqual(row["dz"], row["t"] / 2)
        self.assertEqual(
            [row[k] for k in ["positive", "zero", "negative", "same_sign"]],
            [2, 1, 1, 4],
        )
        self.assertIsNone(s.paired(a, np.zeros_like(b))["percent_of_B"])

    def test_absolute_tail_includes_ties(self):
        row = s.summarize_controls([0] * 98 + [-2, 3], 2)
        self.assertEqual(row["absolute_tail_count"], 2)
        self.assertEqual(row["fraction"], 0.02)
        self.assertAlmostEqual(row["mcse"], row["sd"] / 10)
        with self.assertRaises(ValueError):
            s.summarize_controls([0] * 99, 1)

    def test_no_extreme_draw_is_uncertain(self):
        row = s.summarize_controls([0] * 100, 1)
        self.assertEqual(row["exact_ci95"][0], 0)
        self.assertGreater(row["exact_ci95"][1], 0.03)

    def test_baseline_miss_stops(self):
        baseline = json.loads((s.PARENT / "results.json").read_text())["estimates"][
            "interaction"
        ]
        s.check_baseline(baseline)
        with self.assertRaises(ValueError):
            s.check_baseline(dict(baseline, t=baseline["t"] + 0.002))


ARCHIVE = Path(os.environ.get("BR002_ARCHIVE", s.ARCHIVE))


@unittest.skipUnless(ARCHIVE.exists(), "requires pinned BR-001 archive")
class ArchiveChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sessions, cls.counts, cls.digest = s.load(ARCHIVE)

    def test_counts_and_no_terminal_rows(self):
        self.assertEqual(self.counts["A"]["retained"], 17089)
        self.assertEqual(self.counts["B"]["retained"], 18408)
        for session in self.sessions:
            self.assertFalse(session.b[59::60].any())
            self.assertTrue(np.all(session.a <= session.b))
            np.testing.assert_array_equal(session.a[session.cp], session.b[session.cp])

    def test_exact_parent_design_all_participants(self):
        for session, d in zip(self.sessions, s.parent.records(ARCHIVE), strict=True):
            x, sep, y, _ = s.parent.design(d)
            np.testing.assert_array_equal(session.x[session.a], x)
            np.testing.assert_array_equal(session.separate[session.a], sep)
            np.testing.assert_array_equal(session.response[session.a], y)

    def test_each_sampled_mask_preserves_counts_by_block(self):
        digest = hashlib.sha256()
        for m in range(s.MASKS):
            rng = np.random.Generator(np.random.PCG64(s.SEED + m))
            for session in self.sessions:
                keep = s.random_mask(session, rng, digest)
                self.assertFalse(keep[59::60].any())
                self.assertTrue(keep[session.cp].sum() == 236)
                np.testing.assert_array_equal(
                    np.add.reduceat(keep, range(0, 480, 60)),
                    np.add.reduceat(session.a, range(0, 480, 60)),
                )
        saved = s.HERE / "results.json"
        if saved.exists():
            report = json.loads(saved.read_text())
            self.assertEqual(report["masks_sha256"], digest.hexdigest())
            self.assertEqual(report["pairing_sha256"], self.digest)
            self.assertEqual(report["counts"], self.counts)


if __name__ == "__main__":
    unittest.main()
