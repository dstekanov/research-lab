# BR-003A · Emergence of autonomous belief revision

**RQ11 has highest priority.** Can an LLM agent learn when to revise a belief by interacting with persistent memory, without a programmed revision strategy or explicit cognitive instructions? The primary interest is condition C, a generic goal and optional neutral storage tools.

**Outcome · Partially addressed in prior work.** The evidence leaves a narrow causal comparison unresolved. ScrambleToolBench already combines temporary failures and persistent remapping. DejaVuBench includes discretionary files but teaches correction. HABIT-Bench tests habits, changes and exceptions. A comparison with identical ordered raw evidence in a stateless control could isolate the contribution of durable notes. It would still leave open whether training had already supplied the strategy.

[Standalone evidence explorer](report.html) · [Review](LITERATURE-REVIEW.md) · [Closest prior work](RELATED-WORK.md) · [Gaps by question](RESEARCH-GAPS.md) · [Novelty challenge](NOVELTY.md)

## Review record

Parent [BR-001](../br-001/STRATEGY.md). Exploratory structured review completed through strategy, awaiting owner decision. The [original plan](PLAN.md) and [search protocol](SEARCH-PROTOCOL.md) were [frozen together](https://github.com/dstekanov/research-lab/commit/773ed814771e6eafb6b10adedd112faef7e3c16f) with RQ11 before the review search. No retrospective amendment. No behavioural model runs or new human data.

- The [search record](SEARCH-LOG.md) covers public sources, terminology, all seven supplied leads and access failures. [Screening dispositions](SCREENING.json) record additional reviewed exclusions, linked preprints and exploratory ID checks.
- The [matrix in JSON](EVIDENCE-MATRIX.json) is the curated source for the [CSV export](EVIDENCE-MATRIX.csv). [Coverage](coverage.json) reports 72 retained works. We examined methods and results or algorithms and examples for 28, and used abstracts for 44. RQ tags indicate relevance to questions and can overlap. A paper's `rq11` field describes its implication even when only indirectly relevant.
- Each ID links to [retrieval metadata](SOURCES.json). Primary SHA-256 identifies the downloaded PDF, article XML or metadata response containing the abstract. Some Europe PMC queries contain several abstracts. Locate the relevant one by DOI. Supporting responses include search results used to check venues and may contain unrelated records. Read `publication_type` with `peer_review`, since an arXiv version and its publication can differ. Unknowns are explicit. Links to available software do not certify functionality.
- [Independent checks](AUDIT.md) and [referee rulings](REFEREE.md) restrict the conclusions. The main extractor and referee shared one Codex context. Other Codex contexts checked selected original claims, assessed the scientific argument and challenged novelty. All shared a platform. No independent human peer review.
- [Ranked hypotheses](HYPOTHESES.md) lead to [one proposal](PROPOSED-BENCHMARK.md) and a [decision for the owner](STRATEGY.md). **BR-003B is proposed only.** No approval, computation or experiment follows automatically.

## Verify or rebuild locally

Use Python 3.11 from this directory. The checks and renderer use the standard library. No network is needed to verify internal consistency. Archive identity requires the separate original responses described in the search log.

```sh
python3 verify.py
python3 render.py --check
python3 -m unittest -v test_review
```

To regenerate derivatives after reviewing a change to the curated records, run `python3 verify.py --write` then `python3 render.py`. The default verifier checks CSV and coverage without writing. The report embeds the full matrix and runs locally. Its external source links require connectivity. On 2026-12-27 UTC, headless Chrome in offline mode at 1366 × 870 and 390 × 844 displayed the report without horizontal overflow. Filtering on RQ11 and detailed inspection, empty search, evidence links, reset behaviour and keyboard collapse passed.

The workflow followed manual review analogues of the validated controller at [e6132d8](https://github.com/dstekanov/research-lab/commit/e6132d861f8edda2027891296955a372c2cb8c96). Execution produced an evidence table. Review checked locators, classifications and counts. No numerical behavioural outcome schema was applied. Recovery should preserve the [extraction checkpoint](https://github.com/dstekanov/research-lab/commit/ea9dafa), version mismatches and dated corrections.
