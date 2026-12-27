# BR-003A · Search and extraction record

2026-12-27 UTC, after [protocol freeze](https://github.com/dstekanov/research-lab/commit/773ed814771e6eafb6b10adedd112faef7e3c16f). Structured purposive review through the execution date. No exact equivalence between the date of access and database currency is assumed.

## Disposition

[Recalculate coverage](verify.py) with `python3 verify.py`. [The retained set](coverage.json) contains 72 works, including computational methods and secondary context. We inspected methods and results or algorithm and illustrations for 28 works and used abstract-level evidence for 44. A downloaded PDF alone never raised the evidence level. We went beyond an approximate target of 15–25 to check three unusually close late counterexamples S64, S71 and S72. Eligibility and the core question stayed fixed. RQ11 tags mark relevance, including contrary and indirect evidence. They do not count demonstrations of autonomy.

[Disposition records](SCREENING.json) also list 12 deliberate exclusions, seven linked preprints and 13 title-only or mismatched exploratory lookups. This ledger covers the curated retrieval set. Search engine rankings, unscreened hits, additional conference listings for a work, repeated API hits and unresolved index suggestions are outside this denominator. A single work can appear across years or venues. For example, retain one S01 across multiple OpenReview listings and S41 across ACL and arXiv. S10 uses the revised title and version from December. Check prospective novelty again before committing any study. The review has one primary extractor and selective second reads, no blind dual eligibility screen and no exhaustive language or database coverage.

## Resolution of supplied leads

| ID | Verification route and status | Relevance |
|---|---|---|
| S01 | [arXiv v2](https://arxiv.org/abs/2605.12978v2), [NeurIPS poster](https://neurips.cc/virtual/2026/poster/148715) and OpenReview vagovELSsT | Agent chooses consolidation, episodic control challenges it |
| S02 | [arXiv v1](https://arxiv.org/abs/2605.06527v1), CoRR record pcqQKWZ6Ed and [code README](https://github.com/icedreamc/STALE). Peer review unverified | Stale premises and implicit action probes |
| S03 | [arXiv v2](https://arxiv.org/abs/2609.29144v2). OpenReview title searches did not confirm acceptance | Task isolation and gate supervision |
| S04 | [arXiv v1](https://arxiv.org/abs/2610.09008v1) and [LP4FM workshop poster](https://openreview.net/forum?id=jXE0A1Pv0T) confirmed through public OpenReview search API | Ownership and provisional beliefs |
| S05 | Nature page failed, DOI confirmed by Crossref and [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC13447824/). Nature Communications | Generative consolidation model |
| S06 | [PubMed 41933851](https://pubmed.ncbi.nlm.nih.gov/41933851/) challenged the browser. [Europe PMC MED record](https://europepmc.org/article/MED/41933851) resolved the NeuroImage abstract. Publisher page and PDF returned 403 despite OpenAlex indexing open access | Integration versus segmentation, limited to abstract |
| S07 | [PubMed 42557479](https://pubmed.ncbi.nlm.nih.gov/42557479/) via web and [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC13590411/), Nature Human Behaviour | Instructed colour task, correlates of state transitions |

Use [SOURCES.json](SOURCES.json) for primary URL and byte SHA-256 plus supporting metadata. [Evidence matrix](EVIDENCE-MATRIX.json) pins the paper version and exact locator. For arXiv, year is first posting and the checked version may be later. Peer review is a record-level qualification. Journal publication or conference acceptance does not certify any result. General preprint labels mean the reviewed version is a preprint and further venue status is unknown unless specified. Availability refers to declarations or linked releases. No repository was executed.

## Routes and failures

The extractor used the web and literature indexes below for discovery, then retrieved scholarly originals via public HTTPS GET. Python 3.11 with requests, Beautiful Soup and PyMuPDF was used locally to extract metadata, search page text and inspect methods, figures, tables and prompts. PDF numbers count file pages. Recheck raw bytes with `curl -fL "$URL" -o "$ID"` for each primary response and `python3 verify.py --cache DIR` on the containing directory. HTML, JSON responses and unversioned PDF links can change. On mismatch, investigate against the pinned publication before reusing any extraction. Preserve originals privately. No provider fees or model evaluation calls were requested. Usage cost is unknown.

- OpenAlex and Crossref queries for `LLM belief revision` returned records. Semantic Scholar's Graph search returned HTTP 429. Used DOI, PubMed, Europe PMC, publisher, arXiv and venue searches as alternatives.
- OpenReview HTML and some direct PDF/API requests failed or presented a browser challenge. Public notes search by title resolved selected ICLR, ICML, NeurIPS, workshop and TMLR records. Rate limits affected late checks, including S30, S32, S33 and S36. No inference of rejection from absence. The [S24 ICLR submission](https://openreview.net/forum?id=rzJlQi3rAd) is listed as withdrawn. Its arXiv paper remains evidence at preprint level.
- Used ACL Anthology for S31/S41, NeurIPS program for S01, proceedings for Toolformer and Reactive Exploration, the Eleanor Spens author site, the STALE public repository and eLife articles via Europe PMC. The eLife landing page challenged the client. Europe PMC full-text retrieval failed for S19, so we retained the abstract. Some PDFs outside the deep set emitted graphics warnings. No image-derived statistics were used.
- Followed S11 forward via Europe PMC MED/31433294/citations to S07 and S07 backward via MED/42557479/references to S11. An earlier query with an incorrect PubMed ID 31456545 was discarded. Followed S30's reference to S35, S36 to S44, S06 to S20. Other leads came from known titles, identifier lookups, BR-001, the coordinator and independent novelty challenge. Search strings complement the [per-record retrieval list](SOURCES.json). This is selective citation tracing.
- OpenReview search terms included title prefixes up to 64 characters of arXiv records, plus `Useful Memories Become Faulty`, `STALE: Can LLM Agents`, `Task-Specific Agent Memory`, `Scope-Aware Commit Rules`. Broad results may contain unrelated notes. Only exact work matches support venue claims.

## Europe PMC queries

Core result search, first four hits per query. Extending this cutoff and following more citation chains could change coverage.

```
DOI:10.1038/s41467-026-74357-6
EXT_ID:41933851 AND SRC:MED
EXT_ID:42557479 AND SRC:MED
DOI:10.7554/eLife.46975
AUTH:"Nassar M" AND TITLE_ABS:"change-point" AND TITLE_ABS:"learning"
AUTH:"Gershman S" AND TITLE_ABS:"latent cause" AND TITLE_ABS:"updating"
AUTH:"Schapiro A" AND TITLE_ABS:"complementary learning systems"
AUTH:"Behrens T" AND TITLE_ABS:"volatility" AND FIRST_PDATE:[2006-01-01 TO 2010-12-31]
AUTH:"Spens E" AND AUTH:"Burgess N"
TITLE:"catastrophic forgetting" AND AUTH:"Kirkpatrick J"
TITLE_ABS:"reconsolidation" AND AUTH:"Nader K" AND FIRST_PDATE:[2000-01-01 TO 2001-12-31]
TITLE_ABS:"contextual inference" AND AUTH:"Heald J"
TITLE_ABS:"latent cause" AND AUTH:"Gershman S" AND FIRST_PDATE:[2008-01-01 TO 2018-12-31]
AUTH:"Nassar M" AND TITLE_ABS:"oddball"
TITLE:"Adaptive learning is structure learning in time"
```

## Web index queries

- `"s41467-026-74357-6" memory OR inference`
- `41933851 PubMed memory`
- `LLM autonomous persistent memory spontaneous tool use without prompt memory management agent benchmark 2026`
- `LLM benchmark changepoint detection oddball nonstationary hidden regimes change point adaptation inference learning 2026`
- `site:arxiv.org 2026 spontaneous memory management LLM without explicit prompting autonomous memory tool use`
- `site:arxiv.org belief revision agent memory "temporary" persistent benchmark dynamic knowledge changes exception reversals`
- `site:arxiv.org 2026 emergent cognition intrinsic information seeking spontaneous metacognition exploration LLM agents tool use unprompted`
- `site:arxiv.org agentic continual learning memory evolving nonstationary environments rule shifts hidden agents counterfactual benchmark 2612`
- `site:arxiv.org LLM agent "belief revision" Bayesian evidence accumulation belief updating change points oddballs`
- `site:arxiv.org emergent self correction without feedback spontaneous self-correction LLM scaffolding prompting calibration`
- `site:arxiv.org memory agent benchmark December 2026 conflict stale updating interference implicit consolidation memory agent STALE`
- `site:openreview.net ICLR 2025 LongMemEval self correction Huang 2024`
- `site:proceedings.neurips.cc Reflexion Self Refine Toolformer A-MEM`
- `site:proceedings.mlr.press ICML exploration non-stationary reinforcement learning continual Sutton`
- `site:openreview.net "TMLR" continual learning concept drift`
- `site:github.com STALE memory agent implicit conflict benchmark CUPMem`
- `site:arxiv.org "belief revision" "memory" benchmark temporary persistent drift preference conflicts`
- `site:arxiv.org hidden rules LLM adaptation memory environment benchmark change non stationary beliefs`
- `site:arxiv.org unprompted spontaneous autonomous memory agents generic tools epistemic exploration memory management persistent`
- `"autonomous" "belief revision" LLM agent memory benchmarks 2026 implicit updates`
- `"temporary" "persistent" LLM agent memory benchmark preference changes exceptions 2026`
- `"non-stationary" LLM agents memory benchmark changing rules regimes exploration 2026 adaptation`
- `LLM agents surprise oddball reversal learning Bayesian change points humans memory volatility 2026`
- `site:arxiv.org Sutton continual backprop non stationary learning loss plasticity continual learning`
- `site:arxiv.org "concept drift" adaptation detection gradual recurrent abrupt Gama`
- `site:arxiv.org "intrinsic" "information seeking" LLM active learning agents curiosity environment 2026`
- `site:arxiv.org 2612 memory continual learning agent benchmark memory management December 2026`
- `"Comparative reversal learning reveals" arxiv`
- `site:arxiv.org LLM "belief revision" unexpected outcome reversal adaptation benchmark December 2026`
- `site:arxiv.org LLM "outliers" "changepoints" recurrent latent state memory`
- `"Useful Memories Become Faulty" NeurIPS OpenReview published acceptance`
- `"STALE: Can LLM Agents Know" conference proceedings OpenReview`
- `"Task-Specific Agent Memory For Continual Learning" OpenReview proceedings`
- `"Whose Memory Is It?" "LP4FM" OpenReview 2026`
- `"To update or to separate" Boeltzig full text Neuroimage 121898`
- `site:arxiv.org "intrinsic" "information" autonomous epistemic behavior curiosity active exploration learning agents LLM`
- `site:arxiv.org "self-organized" learning emergent cognition agent interaction episodic memory world model`
- `site:openreview.net "Published in Transactions on Machine Learning Research" continual learning concept drift online continual learning evaluation`
- `site:arxiv.org "spontaneous" self-correction language reasoning models unprompted intrinsic correction learning without reward`
- `site:arxiv.org "agent" "information seeking" curiosity active learning language models unknown unknowns knowledge gaps`

## Full-text discovery queries

Used for lead generation, with abstracts and papers checked directly. Rewritten snippets are excluded from the evidence matrix.

- `LLM memory management spontaneous unprompted read write agent memory without explicit instructions`
- `temporary persistent preference changes exceptions belief updating agent memory benchmark`
- `LLM regime shifts nonstationary learning change adaptation in context hidden environment exploration`
- `emergent tool use spontaneous information seeking autonomous epistemic agency`
- `LLM contextual belief revision counter evidence conflicts selective revision outliers repeated observations`
