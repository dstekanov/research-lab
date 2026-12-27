"""Validate the saved scientific record, regeneration and cross-check failure cases."""

import copy
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import numpy as np

import render
import verify

HERE = Path(__file__).resolve().parent


class EvidenceChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((HERE / "results.json").read_text())

    def test_reject_wrong_cohort_or_masks(self):
        for key in ("counts", "pairing_sha256", "masks_sha256"):
            changed = dict(self.data)
            changed[key] = None
            with self.assertRaises(ValueError):
                verify.crosscheck(self.data, changed)

    def test_reject_individual_mask_and_missing_mask(self):
        for i in (0, 99):
            changed = copy.deepcopy(self.data)
            changed["controls"]["mean_differences"][i] += 2e-5
            with self.assertRaises(ValueError):
                verify.crosscheck(self.data, changed)
            changed["controls"]["mean_differences"].pop(i)
            with self.assertRaises(ValueError):
                verify.crosscheck(self.data, changed)

    def test_reject_primary_miss(self):
        for arm in ["A", "B", "paired"]:
            changed = copy.deepcopy(self.data)
            row = changed[arm] if arm == "paired" else changed[arm]["interaction"]
            row["t"] += 0.002
            with self.assertRaises(ValueError):
                verify.crosscheck(self.data, changed)

    def test_report_aggregates(self):
        a, b = self.data["A"], self.data["B"]
        delta = self.data["paired"]
        self.assertAlmostEqual(
            delta["mean"], a["interaction"]["mean"] - b["interaction"]["mean"]
        )
        self.assertEqual(delta["positive"] + delta["negative"] + delta["zero"], 39)
        self.assertEqual(delta["decision"], "inconclusive")
        controls = self.data["controls"]
        self.assertEqual(len(self.data["C"]), 100)
        for i, mask in enumerate(self.data["C"]):
            self.assertEqual(mask["seed"], 20261227 + i)
            self.assertAlmostEqual(
                mask["interaction"]["mean"] - b["interaction"]["mean"],
                controls["mean_differences"][i],
            )
        self.assertEqual(controls["absolute_tail_count"], 0)
        self.assertLess(
            max(abs(x) for x in controls["mean_differences"]), delta["mean"]
        )
        for arm in [a, b, *self.data["C"]]:
            np.testing.assert_allclose(
                arm["changepoint"]["mean"] - arm["oddball"]["mean"],
                arm["interaction"]["mean"],
                rtol=0,
                atol=1e-5,
            )
            for fit in arm["fits"].values():
                self.assertEqual(
                    fit, dict(converged=39, kappa_low=0, kappa_high=2, coefficients=0)
                )

    def test_render_is_reproducible(self):
        artifacts = render.generate(self.data)
        for name, content in artifacts.items():
            self.assertEqual(content, (HERE / name).read_text(encoding="utf-8"))
            if name.endswith(".svg"):
                ET.fromstring(content)
                self.assertIn(content.strip(), artifacts["report.html"])
        self.assertEqual(artifacts["controls.svg"].count('fill="#0b6559"/>'), 100)
        self.assertNotIn("src=", artifacts["report.html"])


if __name__ == "__main__":
    unittest.main()
