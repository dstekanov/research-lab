READY

# BR-003A · Referee review

## Rulings and evidence

I reviewed the [methods audit](AUDIT.md), separate scientific assessment and independent novelty challenge against the [evidence matrix](EVIDENCE-MATRIX.json). The scientific assessor worked from supplied records. The methods reviewer checked original PDFs for the priority sample. The novelty reviewer independently searched for counterexamples. Referee synthesis shares context with the primary extractor, so these are complementary Codex checks with no independent human peer review.

| Objection | Ruling and consequence |
|---|---|
| The proposed phenomenon already has a direct test | **Sustained for the broad claim.** [S64 pp. 5–7 and App. A](https://arxiv.org/pdf/2608.02358v1#page=7) is the strongest joint test of transient failures and hidden remappings with optional edits. [S71 §3.2](https://arxiv.org/pdf/2612.10884v1#page=6) is the closest ordinary-file design. The former supplies structured state and identifiable timeouts. The latter coaches revision. Retain only the narrower comparison. |
| A correct action proves that a stale rule was replaced | **Sustained objection.** [S71 Fig. 4](https://arxiv.org/pdf/2612.10884v1#page=8) shows a policy returning to an earlier rule. A stable fallback procedure can succeed across both versions. Score a first prediction before feedback or retry. |
| Neutral-looking tools remove prompts as a cause | **Sustained objection.** [S25 §7](https://arxiv.org/pdf/2611.12412v2#page=9) shows clause sensitivity. [S10 Table 12](https://arxiv.org/pdf/2609.05441v2#page=29) changes order in a replay. A [distinct chronological retrieval path](https://github.com/smshweta/merit-bench/blob/6ba67055d62400115fcfeff31691d2152408b49b/merit/memory_llm.py#L137-L185) can add a decision cue. Audit headers separately from order. |
| No memory is already an information-matched control | **Overturned as a general claim.** [S26 App. E.1](https://arxiv.org/pdf/2608.04003v1#page=32) removes access. [S72 p. 7](https://arxiv.org/pdf/2610.24520v2#page=7) varies information and token budgets. Its [p. 23 prompt](https://arxiv.org/pdf/2610.24520v2#page=23) bars updates at choice time. Retain a common raw transcript and audit realized exposure. |
| Reinstatement implies relearning, and more memory should help | **Overturned.** S19–S21 supply alternatives based on re-expression, S01 makes episodes competitive with consolidation, and S72 Table 3 shows compacted history outperforming the tested memory methods in the GLM setting. Separate fresh learning, retrieval and fallback. |
| The review proves novelty or a new cognitive mechanism | **Sustained objection.** Search and training visibility are incomplete. A novelty tool can withhold judgment even when a review is ready. An unobserved system prompt or learned tool policy remains a live explanation. |

## Unresolved issues

An existing PolicyDesk trace may already support a first-action reanalysis, but that would not remove the original memory guidance. Complete training histories and provider-side instructions are often unavailable. Most novelty-critical claims concern recent preprints. Source versions, operational scoring, feasibility and the computational budget must be rechecked before any future protocol. BR-001's numerical concern remains open.

## Surviving claim

The records warrant proposing a matched-information test of spontaneous **expression** under condition C. No reviewed contrast established the corresponding incremental effect of discretionary persistence across initially indistinguishable surprises, local exceptions and returns. This is a bounded conclusion about the sample. The status permits strategic discussion only. It conveys no novelty certification, authority to run BR-003B or authority to submit a paper.
