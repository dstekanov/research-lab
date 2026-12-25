"""Numerical identities and regression checks. Integration uses only the pinned ZIP."""

import json
import unittest
from pathlib import Path

import numpy as np
from scipy.optimize import approx_fprime

import analyze as a

HERE = Path(__file__).resolve().parent
ARCHIVE = a.ROOT / "setup-local" / a.ZIP


class MathChecks(unittest.TestCase):
    def test_signed_wrap(self):
        actual = np.rad2deg(a.angle(np.deg2rad([1, 359, 0]), np.deg2rad([359, 1, 360])))
        np.testing.assert_allclose(actual, [2, -2, 0], atol=1e-12)

    def test_selection_never_crosses_a_boundary(self):
        start = np.array([1, 0, 0, 1, 0, 0], bool)
        odd = np.array([1, 0, 1, 0, 1, 0])
        mask, c = a.selection(start, odd, np.ones(6, bool))
        self.assertEqual(mask.tolist(), [True, False, False, True, True, False])
        self.assertEqual((c["block_ends"], c["after_oddball"]), (2, 1))

    def test_reset_and_no_future_effect(self):
        params = (
            np.array([True, True, False, False]),
            np.array([True, False, True, False]),
            np.full(4, 0.1),
            np.full(4, 1 / 30),
            0.14,
        )
        r, s = a.beliefs(np.zeros(4), *params)
        r2, s2 = a.beliefs(np.array([0.0, 1.0, 0.0, 1.0]), *params)
        np.testing.assert_array_equal(r, r2)
        self.assertEqual(s[0], s2[0])
        self.assertEqual(s[0], s2[2])
        self.assertEqual(r[0], r[2])
        self.assertGreater(r[3], r[1])

    def test_von_mises_gradient(self):
        x = np.eye(7)
        y = np.arange(7) / 10
        params = np.arange(1, 9, dtype=float) / 2
        grad = approx_fprime(params, lambda p: a.objective(p, x, y)[0], 1e-7)
        np.testing.assert_allclose(grad, a.objective(params, x, y)[1], atol=1e-6)

    def test_denominator(self):
        result = a.summarize([1.0, 2.0, 3.0])
        self.assertEqual(result["df"], 2)
        self.assertAlmostEqual(result["sem"], 1 / np.sqrt(3))

    def test_decisions(self):
        estimates = {k: dict(t=t, mean=m, sem=s) for k, (t, m, s) in a.TARGETS.items()}
        estimates["interaction"]["t"] += 0.051
        self.assertFalse(a.compare(estimates)["interaction"]["t"]["within"])
        self.assertTrue(a.compare(estimates)["interaction"]["sem"]["within"])


@unittest.skipUnless(ARCHIVE.is_file(), "requires the verified original ZIP")
class ArchiveChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.actual = a.analyze(ARCHIVE)
        cls.saved = json.loads((HERE / "results.json").read_text())

    def test_counts(self):
        c = self.actual["counts"]
        self.assertEqual(c, self.saved["counts"])
        self.assertEqual(c["rows"], 39 * 480)
        self.assertEqual(c["retained"], 17089)
        self.assertEqual(
            c["retained"] + c["nonfinite"] + c["block_ends"] + c["after_oddball"],
            c["rows"],
        )

    def test_supplement_reparameterization(self):
        d = self.actual["estimates"]
        self.assertAlmostEqual(
            d["changepoint"]["mean"] - d["oddball"]["mean"],
            d["interaction"]["mean"],
            places=6,
        )
        self.assertAlmostEqual(
            (d["changepoint"]["mean"] + d["oddball"]["mean"]) / 2,
            d["surprise"]["mean"],
            places=6,
        )

    def test_all_saved_metrics(self):
        for name, row in self.actual["estimates"].items():
            for k, value in row.items():
                np.testing.assert_allclose(
                    value,
                    self.saved["estimates"][name][k],
                    rtol=1e-5,
                    atol=1e-7 if k != "p" else 1e-24,
                )
        self.assertEqual(self.actual["bounds"], self.saved["bounds"])
        self.assertAlmostEqual(
            self.actual["fixed_interaction"]["t"],
            self.saved["fixed_interaction"]["t"],
            places=4,
        )

    def test_partial_agreement_preserved(self):
        c = self.actual["comparison"]
        self.assertFalse(c["interaction"]["t"]["within"])
        self.assertTrue(
            c["interaction"]["mean"]["within"] and c["interaction"]["sem"]["within"]
        )
        self.assertEqual(
            sum(not s["within"] for row in c.values() for s in row.values()), 6
        )
