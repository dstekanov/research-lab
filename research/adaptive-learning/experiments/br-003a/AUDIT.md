READY

# BR-003A · Independent methods check

## Recalculation

The coordinating Codex context checked the [extraction checkpoint](https://github.com/dstekanov/research-lab/commit/ea9dafa) separately from the workstream extractor on 2026-12-27 UTC. The CSV and JSON agreed field by field, with 72 unique normalized titles and identifiers. Depth counts were 28 inspections of methods and results, including algorithms and illustrations, plus 44 abstract-level records. Of these 72, 58 were tagged for RQ11. The [screening ledger](SCREENING.json) also lists seven merged versions, twelve exclusions and thirteen title-only lookups. Recompute with `python3 verify.py` against [coverage.json](coverage.json). These are coverage counts, never model scores.

All 72 primary SHA-256 digests matched the extractor's saved responses. Twenty PDF digests also matched separate retrievals. Recheck archived primary responses with `python3 verify.py --cache DIR` as described in the [search log](SEARCH-LOG.md). Hash agreement establishes document identity, with no guarantee of correct interpretation.

## Method checks

The coordinator prioritized threats to novelty. The [matrix](EVIDENCE-MATRIX.json) gives locators. The independent sample was purposive and shared research instructions with the extractor. It did not reproduce models or independently screen the entire search space.

- S01–S04. Optional versus mandatory compression and the raw-episode control, direct versus implicit probes, family-labelled versus learned routing, and explicit acceptance gates support the distinction between optional actions and structured management. For STALE, the abstract's strongest general model and the prototype are different rows. A preliminary verifier note cited Table 1. Both readers confirmed **Table 2 on p. 7** for the results. Appendix E.1 separates the history prompt from the privileged grader. Appendix F gives the prototype's explicit mechanism.
- S08–S10. Synthetic shift training, the default AdaExploreBench prompt in Fig. 16 and the MERIT presentation replay confirm that foreknowledge and display order matter. The retrieval pipeline can itself do conflict resolution.
- S24–S27. The ContReAct system prompt invites exploration. The shared-store recheck instruction changes access. PAST-Bench removes state in its persistence-off arm. EvoLink-Bench distinguishes permitting an update from observing it.
- S28–S33. Checked explicit change reports in passive games, switch forewarning in the reversal task, CAPTURE's multi-timescale mechanism, reuse decisions under varying prompts, BeliefShift's elicited state and the filesystem study's specialist prompts. An omitted prompt remains unknown.
- S64, S71 and S72. The closest counterexamples prompted three additional detailed reads beyond the approximate target. ScrambleToolBench injects structured state and gives timeout feedback. DejaVuBench coaches correction and separates lasting from transient state. HABIT-Bench evaluates scoped behaviour under weak evidence with different context budgets.

## Consequences

No material extraction discrepancy survived this sample. The assessment can proceed. Status applies to the review's evidence trail only. No comprehensive validation of peer-review history, raw experimental outputs, hidden prompts, provider training or benchmark contamination was possible. No conclusion of first discovery follows from failing to find an exact prior test.

## Independent trace

The [PDF checks](source-audit.json) give the exact independent comparison set, pages and cautions. The [scientific assessment](ASSESSMENT.md) used a separate context without the methods audit. The [novelty challenge](../../../../research-pipeline/novelty/reviewed/review.md) came from a fresh search. To check the mapping and independently retabulate the RQ11 subset, run in this directory with Python 3.11.

```sh
python3 - <<'PY'
import collections, csv, json
rows = list(csv.DictReader(open("EVIDENCE-MATRIX.csv", encoding="utf-8")))
assert rows == [{k: str(v) for k, v in x.items()} for x in json.load(open("EVIDENCE-MATRIX.json"))]
checks = json.load(open("source-audit.json"))["sources"]
index = {x["id"]: x["sha256"] for x in rows}
assert len(set(x["id"] for x in checks)) == len(checks)
assert all(index[x["id"]] == x["sha256"] for x in checks)
print(len(checks), collections.Counter(x["verification"] for x in rows if "RQ11" in x["rq"].split()))
PY
```

The coordinator also compared normalized titles with article pages, first PDF pages, full-text XML or the matching DOI row in Europe PMC. All 72 matched. The check removes spacing, punctuation and case distinctions. It does not independently validate every claim or authorship field.
