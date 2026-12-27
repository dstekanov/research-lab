"""Offline rule fixtures and regression checks for reviewed public examples."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from novelty import assess, loads

ROOT = Path(__file__).parent


def example(name):
    return loads((ROOT / "novelty" / "examples" / (name + ".json")).read_bytes())


def fixture():
    return {
        "id": "TEST", "as_of": "2026-01-01", "question": "Fixture question",
        "proposal": "Fixture proposal", "facets": {"task": "Task", "control": "Control"},
        "sources": [{
            "id": "A", "title": "Fixture A", "year": 2025, "access": "primary",
            "url": "https://example.org/a", "finding": "Opposite effect in fixture.",
            "comparisons": {
                "task": {"relation": "same", "locator": "Methods p. 1",
                         "reason": "Both use the same task."},
                "control": {"relation": "different", "locator": "Table 2",
                            "reason": "Only the proposal matches information."},
            },
        }],
        "searches": [{"date": "2025-12-31", "index": "Fixture", "query": "task",
                      "status": "complete", "limits": "Fixture scope", "records": ["A"]}],
        "challenges": [], "gaps": [],
    }


class TestAssessment(unittest.TestCase):
    def setUp(self):
        self.p = fixture()
        self.a = self.p["sources"][0]

    def test_examples(self):
        result = assess(example("BR-002"))
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertEqual(result["by_source"]["NBF2019"]["same"], ["restore"])
        result = assess(example("BR-003A"))
        self.assertEqual(result["decision"], "BLOCKED")
        for row in result["by_source"].values():
            self.assertEqual(len(row["unknown"]), 6)

    def test_replay(self):
        before = copy.deepcopy(self.p)
        report = assess(self.p)
        self.assertEqual(report["decision"], "CANDIDATE_DELTA")
        self.assertEqual(before, self.p)
        self.assertEqual(report, assess(dict(reversed(self.p.items()))))
        self.a["finding"] = "Different finding."
        self.assertEqual(report["packet"], before)
        self.assertNotEqual(report["input_sha256"], assess(self.p)["input_sha256"])

    def test_never_pool_partial_matches(self):
        b = copy.deepcopy(self.a)
        b.update(id="B", url="https://example.org/b")
        b["comparisons"]["control"]["relation"] = "same"
        b["comparisons"]["task"]["relation"] = "different"
        self.p["sources"].append(b)
        self.p["searches"][0]["records"].append("B")
        self.assertEqual(assess(self.p)["decision"], "CANDIDATE_DELTA")
        b["comparisons"]["task"]["relation"] = "same"
        result = assess(self.p)
        self.assertEqual(result["decision"], "REPLICATION_ONLY")
        self.assertEqual(result["full_matches"], ["B"])
        self.p["gaps"].append("Check a competing result.")
        result = assess(self.p)
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertEqual(result["full_matches"], ["B"])

    def test_unknown_and_unrelated(self):
        cell = self.a["comparisons"]["task"]
        cell["relation"] = "different"
        self.assertEqual(assess(self.p)["decision"], "INCONCLUSIVE")
        cell["relation"] = "unknown"
        self.assertEqual(assess(self.p)["decision"], "BLOCKED")

    def test_search_failures(self):
        log = self.p["searches"][0]
        for status, ids in [("limited", ["A"]), ("failed", []), ("complete", [])]:
            log.update(status=status, records=ids)
            self.assertEqual(assess(self.p)["decision"], "BLOCKED")
        self.p["sources"].clear()
        self.assertEqual(assess(self.p)["decision"], "BLOCKED")

    def test_challenge(self):
        issue = {"source": "A", "facet": "control", "objection": "Check appendix.",
                 "resolution": None}
        self.p["challenges"].append(issue)
        self.assertEqual(assess(self.p)["decision"], "BLOCKED")
        issue["resolution"] = {"source": "A", "locator": "Appendix p. 3",
                               "reason": "Matched arm documented.", "relation": "same"}
        with self.assertRaises(ValueError):
            assess(self.p)
        self.a["comparisons"]["control"].update(
            relation="same", reason="Matched arm documented.", locator="Appendix p. 3")
        self.assertEqual(assess(self.p)["decision"], "REPLICATION_ONLY")
        self.a["access"] = "indirect"
        with self.assertRaises(ValueError):
            assess(self.p)

    def test_bad_source(self):
        for change in ({"year": True}, {"year": 2027}, {"url": "file:invalid"},
                       {"comparisons": {}}, {"access": "lead"}, {"id": []},
                       {"url": "https://example.org/a?x=y"}, {"finding": " "},
                       {"extra": 1}, {"title": "line\nbreak"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                assess(dict(self.p, sources=[dict(self.a, **change)]))
        for change in ({"id": "B"}, {"url": "https://example.org/b"}):
            with self.assertRaises(ValueError):
                assess(dict(self.p, sources=[self.a, dict(self.a, **change)]))

    def test_bad_packet(self):
        for raw in (b'{"a":1,"a":2}', b'\xff', b' ' * 1_000_001, b'[' * 2000):
            with self.assertRaises(ValueError):
                loads(raw)
        for change in ({"facets": {}}, {"as_of": "2025-02-29"}, {"sources": None},
                       {"challenges": [{}]}, {"gaps": [1]}, {"question": ""}):
            with self.assertRaises(ValueError):
                assess(dict(self.p, **change))
        for change in ({"records": ["B"]}, {"records": ["A", "A"]},
                       {"status": "failed"}, {"date": "2026-01-02"}):
            with self.assertRaises(ValueError):
                assess(dict(self.p, searches=[dict(self.p["searches"][0], **change)]))

    def test_cli(self):
        for data, code in [(self.p, 0), (example("BR-003A"), 1), ({"unexpected": 1}, 2)]:
            run = subprocess.run([sys.executable, "-B", "-m", "novelty"], cwd=ROOT,
                                 input=json.dumps(data), capture_output=True, text=True)
            self.assertEqual(run.returncode, code)
            if code == 2:
                self.assertFalse(run.stdout)
                self.assertNotIn("unexpected", run.stderr)
            else:
                self.assertEqual(json.loads(run.stdout), assess(data))

    def test_metadata_contract(self):
        from novelty.live import DOI, verify

        work = {"DOI": DOI.lower(), "type": "journal-article"}
        self.assertTrue(verify({"status": "ok", "message": work}))
        for invalid in (None, [], {}, dict(work, DOI="different"), dict(work, type="dataset")):
            self.assertFalse(verify({"status": "ok", "message": invalid}))


class TestReview(unittest.TestCase):
    def test_reproduction(self):
        from novelty.review import AXES, RUBRIC
        r = assess(example("BR-001"))
        self.assertEqual(r["decision"], "REPLICATION_ONLY")
        self.assertEqual(set(r["comparison"]["sources"]["NBF2019"]), set(AXES))
        self.assertEqual(r["rubric"].keys(), RUBRIC.keys())
        self.assertEqual(r["rubric"]["Novel"]["judgment"], "challenged")
        self.assertEqual(r["rubric"]["Interesting"]["judgment"], "unknown")
        self.assertIn("unresolved", r["packet"]["proposal"])

    def test_pending(self):
        for case, key in [("BR-002", "inflation"), ("BR-003A", "emergence")]:
            r = assess(example(case))
            self.assertEqual(r["claim_map"][key]["status"], "unknown")
            self.assertTrue(all(v["status"] == "unknown" for v in r["facet_evidence"].values()))
            self.assertTrue(r["blockers"])

    def test_paraphrase_and_already_published_method(self):
        p = fixture()
        a = p["sources"][0]
        a["title"] = "Unrelated wording"
        a["comparisons"]["control"].update(relation="same", reason="Equivalent procedure.")
        self.assertEqual(assess(p)["decision"], "REPLICATION_ONLY")
        a.update(access="unavailable", comparisons={})
        r = assess(p)
        self.assertEqual(r["decision"], "BLOCKED")
        self.assertFalse(r["full_matches"])

    def test_versions(self):
        from novelty.search import groups
        p = fixture()
        a = p["sources"][0]
        a.update(url="https://arxiv.org/abs/1234.56789v1")
        b = copy.deepcopy(a)
        b.update(id="B", url="https://arxiv.org/pdf/1234.56789v2.pdf", dois=["10.1234/X"])
        c = copy.deepcopy(a)
        c.update(id="C", title="Journal version", url="https://doi.org/10.1234/x")
        c["comparisons"]["control"]["relation"] = "same"
        p["sources"].extend([b, c])
        p["searches"][0]["records"].extend(["B", "C"])
        r = assess(p)
        self.assertEqual(r["families"], [["A", "B", "C"]])
        self.assertEqual(r["decision"], "BLOCKED")
        self.assertIn("Reconcile versions", r["blockers"][0])
        self.assertEqual(r["full_matches"], ["C"])
        b.update(url="https://example.org/other")
        self.assertEqual(groups([a, b]), [["A"], ["B"]])
        a["family"] = b["family"] = "paper"
        self.assertEqual(groups([a, b]), [["A", "B"]])

    def test_discovery(self):
        from novelty.search import queries, retrieve
        p = example("BR-003A")
        qs = queries(p)
        self.assertIn("implicit memory conflicts", qs)
        catalog = [{"id": "X", "title": "Conflicts in implicit memory",
                    "url": "https://example.org/x", "family": "W"},
                   {"id": "Y", "title": "Renamed", "url": "https://example.org/y",
                    "family": "W"}]
        hits = retrieve(qs, catalog)
        self.assertEqual(hits[0]["versions"], catalog)
        self.assertEqual(list(hits[0]["matched_queries"]), ["X"])
        self.assertEqual(retrieve(["unseen"], catalog), [])
        for bad in (catalog * 2, [None], [dict(catalog[0], dois=["invalid"])]):
            with self.assertRaises(ValueError):
                retrieve(qs, bad)

    def test_crossref(self):
        from novelty.live import candidates
        pre = {"DOI": "10.1234/a", "title": ["Fixture"],
               "relation": {"is-preprint-of": [{"id-type": "doi", "id": "10.1234/b"}]}}
        final = {"DOI": "10.1234/B", "title": ["Paraphrase"]}

        def fetch(path):
            self.assertIn("query.bibliographic=A+%26+B", path)
            return {"status": "ok", "message": {"items": [pre, final]}}
        r = candidates("A & B", fetch)
        self.assertEqual(r["families"], [["CR1", "CR2"]])
        self.assertEqual(r["status"], "limited")
        for bad in (None, {}, {"status": "ok", "message": {"items": [None]}}):
            with self.assertRaises(ValueError):
                candidates("query", lambda _: bad)

    def test_claims(self):
        p = fixture()
        p["study"] = {key: "Fixture" for key in
                      "hypothesis method dataset model assumptions evaluation contribution".split()}
        evidence = [dict(source="A", locator="Fixture passage", stance="supports",
                         reason="Fixture prediction observed.")]
        p["study"].update(terms=[], comparisons={}, rubric={}, claims={
            "direction": dict(statement="Fixture prediction", evidence=evidence)})
        p["sources"][0]["comparisons"]["control"]["relation"] = "same"
        for stance in ("null", "contradicts"):
            evidence.append(dict(evidence[0], stance=stance, reason="Test annotation only"))
        r = assess(p)
        self.assertEqual(r["decision"], "REPLICATION_ONLY")
        self.assertEqual(r["claim_map"]["direction"]["status"], "mixed")
        self.assertEqual(r["counterevidence"]["direction"], [evidence[-1]])
        self.assertTrue(r["claim_map"]["direction"]["null"])
        self.assertIn("contrary", r["recommendation"]["action"])
        for field, bad in (("stance", "negative"), ("source", "absent"), ("locator", "")):
            with self.assertRaises(ValueError):
                evidence.append(dict(evidence[0], **{field: bad}))
                try:
                    assess(p)
                finally:
                    evidence.pop()

    def test_no_unverified_evidence_or_ratings(self):
        p = example("BR-001")
        s = p["study"]
        rating = s["rubric"]["Novel"]
        for change in ({"claims": []}, {"claims": ["missing"]}, {"reason": ""},
                       {"judgment": 1}, {"score": 1}):
            with self.assertRaises(ValueError):
                assess(dict(p, study=dict(s, rubric={"Novel": dict(rating, **change)})))
        p["sources"][0]["access"] = "indirect"
        with self.assertRaises(ValueError):
            assess(p)

    def test_challenge_and_roles(self):
        from novelty.review import brief, challenge, handoff
        p = example("BR-001")
        blank = brief(p)
        self.assertFalse(blank["sources"] or blank["study"]["rubric"])
        self.assertEqual(assess(blank)["decision"], "BLOCKED")
        other = copy.deepcopy(p)
        other["sources"][0]["comparisons"]["dataset"]["relation"] = "unknown"
        r = challenge(p, other)
        self.assertEqual(r["disagreements"][0]["facet"], "dataset")
        self.assertEqual(r["second"]["decision"], "BLOCKED")
        for bad in (p, example("BR-002")):
            with self.assertRaises(ValueError):
                challenge(p, bad)
        for role in ("scout", "assess", "strategy"):
            view = handoff(r["original"], role)
            self.assertEqual(view["role"], role)
            self.assertIn("NBF2019", view["recommendation"]["basis"]["matches"])

    def test_views(self):
        from novelty.render import render
        p = example("BR-002")
        p["question"] = "<script>alert(1)</script>"
        r = assess(p)
        html = render(r, "html")
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        md = render(r, "markdown")
        self.assertIn("    <script>", md)
        for view in (html, md):
            for word in ("BLOCKED", "NBF2019", "unknown", "Comparative advantage", "paired"):
                self.assertIn(word, view)

    def test_axis_conflict(self):
        p = example("BR-001")
        p["study"]["comparisons"]["NBF2019"]["model"]["relation"] = "different"
        r = assess(p)
        self.assertEqual(r["decision"], "BLOCKED")
        self.assertIn("Reconcile axis", r["blockers"][0])

    def test_role_cli_and_formats(self):
        for case, code in [("BR-001", 0), ("BR-002", 1), ("BR-003A", 1)]:
            for flag, option in [("--role", "assess"), ("--format", "markdown"),
                                 ("--format", "html")]:
                run = subprocess.run([sys.executable, "-B", "-m", "novelty", flag, option],
                                     cwd=ROOT, input=json.dumps(example(case)),
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, code)
                self.assertFalse(run.stderr)
                self.assertIn(case, run.stdout)
                if flag == "--role":
                    self.assertEqual(json.loads(run.stdout)["role"], option)

    def test_unrelated_domain_and_component_overlap(self):
        from novelty.search import queries, retrieve
        p = fixture()
        p.update(question="Does caching reduce compiler latency?",
                 proposal="Benchmark incremental compilation against clean builds.")
        p["facets"].update(task="Compiler latency", control="Clean builds")
        a = p["sources"][0]
        a.update(title="Latency of a compiler", finding="Fixture null result.")
        b = copy.deepcopy(a)
        b.update(id="B", url="https://example.org/b")
        b["comparisons"]["task"]["relation"] = "different"
        b["comparisons"]["control"]["relation"] = "same"
        p["sources"].append(b)
        p["searches"][0]["records"].append("B")
        self.assertTrue(retrieve(queries(p), [{k: a[k] for k in ("id", "title", "url")}]))
        self.assertIn("combination", assess(p)["recommendation"]["action"])

    def test_bad_matrix(self):
        p = example("BR-001")
        for cells in ({"absent": {}}, {"NBF2019": {"unknown": {}}},
                      {"NBF2019": {"method": {"relation": "same"}}}):
            with self.assertRaises(ValueError):
                assess(dict(p, study=dict(p["study"], comparisons=cells)))


class ReviewedRecords(unittest.TestCase):
    def test_post_extraction_and_challenge(self):
        from pathlib import Path
        from novelty import assess, loads
        from novelty.review import challenge
        base = Path(__file__).resolve().parent / "novelty" / "reviewed"
        paired, main, second = (loads((base / f"{name}.json").read_bytes())
                                for name in ("BR-002", "BR-003A", "second"))
        self.assertEqual(assess(paired)["decision"], "CANDIDATE_DELTA")
        review = challenge(main, second)
        for side in ("original", "second"):
            self.assertEqual(review[side]["decision"], "BLOCKED")
            self.assertTrue(review[side]["blockers"])
        self.assertTrue(review["disagreements"])
