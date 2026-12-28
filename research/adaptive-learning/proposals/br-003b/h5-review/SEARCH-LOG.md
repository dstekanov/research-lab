# Retrieval and screening · UTC 2026-12-27, 23:53–23:57

Pre-search plan [here](SEARCH-PROTOCOL.md). Coordinator search using ranked web results, public indexes and publisher or arXiv pages. Exact selected retrieval pins and UTC in [retrieval.json](retrieval.json), public URLs only. Original v2 [84 records](../EVIDENCE-MATRIX.json) and [queries](../QUERIES.json) retained with versions. No text corpus needed for replay. Web ranks and changing documents cannot be recreated offline. The searchable [matrix](matrix.json) links each judgment to a source configuration. Positive means evidence for that feature, not a win on the joint test. Unknown includes mismatched unit, missing prompt or insufficient passage. Never extrapolate a scoped negative to every condition of a paper.

| Indexed query or lookup | Follow-up and limit |
|---|---|
| site:arxiv.org agent memory "competing hypotheses" alternative explanations long horizon belief revision explicit spontaneous | Mostly non-agent statistics and RAG review. Retried with "alternative hypotheses" persistent memory notes, unrelated painting work. Direct arXiv version/PDF lookups below. |
| site:openreview.net uncertainty aware agent memory multiple hypotheses contradiction retention belief maintenance | Truth-Maintained Memory Agent [PDF](https://openreview.net/pdf/b869e47faa435320dcc97159dc4b61c8a917075a.pdf) returned 403 and a browser challenge. Title search on arXiv inconclusive. No methods inference. |
| site:aclanthology.org hypothesis tracking evidence sensitive belief revision agents alternative explanations | S55 duplicate venue, DERELAB and When Tools Hurt LLM Reasoning as unassessed reasoning leads. Reopened N06 for explicit conflict clusters. |
| spontaneous hypothesis generation multiple working hypotheses cognitive science active hypothesis testing experiments | [Satisficing in hypothesis generation](https://pubmed.ncbi.nlm.nih.gov/12516525/) abstract, human alternative generation may fall when one account fits. Klahr and Dunbar as dual-space search lead. No agent effect. |
| site:proceedings.neurips.cc non-monotonic reasoning uncertainty memory competing beliefs agent | POMDP policies and multi-agent filtering outside voluntary externalization. |
| autonomous note taking agent branching external memory self-generated scratchpad implicit metacognition benchmark | [Self-Notes](https://papers.neurips.cc/paper_files/paper/2023/hash/274d0146144643ee2459a602123c60ff-Abstract-Conference.html), NeurIPS 2023 abstract, inline reasoning precedent. No durable comparison inferred. |
| LLM agent memory maintains "multiple hypotheses" ambiguity evidence update beliefs without instruction notes | N02 duplicate mirrors. Prioritized original methods, extraction prompt and appendices instead. |
| assumption based truth maintenance de Kleer multiple contexts reasoning 1986 hypotheses Doyle | Publisher unavailable. [Author PDF](https://www.dekleer.org/Publications/An%20Assumption-Based%20TMS.pdf), Artificial Intelligence 28, p.127 abstract. Assumption sets permit inconsistent alternatives across contexts. Conceptual precedent only. |
| "Belief Memory" 2605.05583 citing BeliefMem agent memory uncertainty citing paper | N02 p.3 backward to S46, S50. Forward link verified in EVO p.11. Inspected EVO pp.4–9,16,23. No second count for discovery-site mirrors. |
| "TEPA" "Revoking Stale Memories" citations 2608.07429 cited by | N12 p.8 cites S02. Forward hits mostly mirrors. |
| "Task-Specific Agent Memory" 2609.29144 citing references agent scope | S03 pp.3,13 backward to Pan et al. on iterative self-refinement. Author mirror de-duplicated. No forward chain verified. |
| Public Semantic Scholar citations by arXiv ID, first 20, N02/N12/S03 | All HTTP 429, alternative indexed searches above. Forward coverage incomplete. |
| site:github.com with EpiCompass prompts, BeliefMem noisy OR and TEPA stale memories | No confirmed release for latter two. Followed S67 p.1 to [belief.py lines 14–30](https://github.com/tianyi-lab/EpiCompass/blob/84f2dd61daf147947c0f51671df0d44c64a4389e/epicompass/belief.py#L14-L30), [update](https://github.com/tianyi-lab/EpiCompass/blob/84f2dd61daf147947c0f51671df0d44c64a4389e/epicompass/update.py#L1-L7) and construction. Inspected pinned adapters in [v2 source log](../SEARCH-LOG.md) as text. |
| Pivotal projects directory | Current listings for research relevance only. |

## Retention and duplicates

Of 84 normalized unique inherited titles and canonical links, 72 S and 12 N, 41 had a prior H5 facet label. Prior depth across all topics was 24 primary passages, 16 inherited methods/results, 43 inherited abstracts and one new abstract. Only 11 of the 41 had primary passage status in v2. None of those labels certifies the full H5 test. [Counts](counts.json) track this pass. Reopened 15, added one new preprint EVO, left 69 at screen level. Stop at the 16 selected agent comparisons. Distinct contextual abstracts and conceptual precedents stay outside that denominator. Preserve v2's missing N08 and uncertain N13. No inference about the count of all indexed hits.

| Aliases or exclusions | Treatment |
|---|---|
| N02 abstract versions, Paperity, alphaXiv, ResearchGate | One arXiv family, v2 used |
| S03 Scope Before You Persist, later Task-Specific title, author mirror | Single arXiv family, v2 used |
| S10 When Does Memory Help and later title, S55 ACL vs preprint | Same work per original version ledger |
| S67 old abstract and new v2 PDF | Same identifier, different medium and hash. Preserve both. All other reopened inherited PDFs matched the inherited SHA. |
| EVO discovery index vs arXiv | Retain original v1 once. No venue assertion. |
| TMMA, N08, unrelated social beliefs, generic uncertainty, architecture-only title hits | Unavailable or lower priority. No direct-negative code from title or abstract alone. |

All 15 arXiv papers in the 16 selected comparisons had the expected latest version in the retrieved submission history. N06 uses its proceedings PDF. Retrieval matched no unpublished runtime, server wrapper or complete implementation. Mechanisms beyond inspected conditions remain unknown.
