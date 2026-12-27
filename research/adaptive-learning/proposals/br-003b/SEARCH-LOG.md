# Targeted search and verification · 27 December 2026 UTC

[Local search plan](SEARCH-PROTOCOL.md) committed at e0c6efa8f5f7191d4e95c692fa644abec8ada36a before expansion. Known history and the owner questions influenced screening. This is a first-party reanalysis with a purposive extension. No claim of systematic coverage.

## Audit trail

[Exact submitted queries grouped by web call](QUERIES.json) distinguish opening a page from searching. [Direct retrieval manifest](SOURCES.json) contains public GET URLs, UTC, HTTP status, bytes, redirects and SHA-256 of decoded response bodies including failures. Read the primary at the [matrix](EVIDENCE-MATRIX.json) locator. Prior-only rows link by S ID to the [original manifest](../../experiments/br-003a/SOURCES.json). Local verification rechecked all 72 earlier cached responses before expanded searching. Downloaded full works and source code remain outside Git. Use a fresh directory and ordinary HTTPS GET for optional source checking, compare bytes before relying on mutable URLs. No external code executed. A challenge HTML response is not evidence.

| Pass | Actual scope and disposition |
|---|---|
| Parent | Read all 72 matrix rows for H4, H5 and H6, including indirect background. Facet means a relevant component, not a direct match. Both contamination and threshold interpretation apply across hypotheses. Parent depth describes earlier work, not a new reading. |
| h4, a4, b4, deep4 | Combined web index and arXiv. Recovered S02 and S10, retained N01, N03, N05, N12, N13. Followed the TEPA lead to the original preprint. Excluded tutorials, aggregators, mirrors and general surveys as primary evidence. Hiatus and bounded-state hits remain leads only. |
| h5, a5, b5, deep5 | Followed mirrored Belief Memory and LProp leads to N02 and N04. Added N06 from ACL. Disjunctive reasoning and active inference hits without a direct note comparison were low priority. OpenReview 0xDjjEfz6T reserved N08, PDF 403, forum verification challenge and API 403. No comparison inferred. |
| h6, a6, b6, b7, c6, deep6 | ACL editing N07, NeurIPS proceedings N09 and journal N10. b6 returned empty. b7 returned unrelated physics and statistical interference among the leading results. Followed S71 p. 4 and references to Hu et al. N11. Recovered S03 under its later title. Excluded other editing-method leads after explicit locality precedents, leaving further implementations unchecked. |
| Citation checks | S71 → N11 and N12 → S02 by bibliography. Europe PMC first page of 25 citing records for S20 (MED 28294944), title triage only, e.g. PPR1127286 change points in humans outside the agent contrast. Semantic Scholar citations for S02 returned 429. No complete forward graph. Nature 503 for N10, retrieved PMC9553081 XML and checked the abstract. |
| repo, s71, ref | Checked public paper links, GitHub listings, raw files and unsuccessful repo search for S71 and S32. No verified operational implementation for those two from this pass. Unlinked drift and supersession repositories remain unevaluated. OpenReview challenge persisted. |
| safety, prices, p1–p3 | Pivotal directory for external relevance only. Inspected official model cards, retirement notices, billing and guides. Excluded retired or deprecated candidates from cost choices. No inference or account calls. |

Search results were ranked and grouped by the index. Screened visible leading titles and followed strongest accessible originals. There is no defensible total number of unique indexed hits. Stopped after the prespecified challenge routes and supplementary countersearches, with gaps intact. The final matrix has 72 earlier works and 12 additions, 24 fresh primary passage checks including 13 earlier papers, one new abstract-level check and 59 carried extractions. No new version counted separately. These are records of prior work, not study participants.

## Version and implementation checks

ArXiv latest abstract pages (abs prefixes) and PDF identifiers were checked for the 13 revisited S records and new arXiv papers. Latest S PDFs matched 12 archived PDF hashes. For S55 the original pin identifies the abstract response, now supplemented by the v2 PDF. That format discrepancy first stopped a blanket digest comparison. Keep both pins. First-version PDFs checked at title and identity level for S01, S03, S10, S55, S72, N02, N03, N05 and N12. S03 v1 uses “Scope Before You Persist” and S10 v1 “When Does Memory Help?”. Use later locators for claims. No assertion that the initial methods are unchanged. N13 is an undated author PDF as retrieved, publication not verified. Treat arXiv evidence as preprint evidence unless separately verified.

| Work | What was actually read |
|---|---|
| S64 | [agent.py lines 304–324](https://github.com/declare-lab/ScrambleToolBench/blob/c9abee1d10d25a534d87bc83e1b628bf72186cad/src/agent.py#L304-L324) elicits exploration and a hypothesis. PDF p. 7 separately specifies structured persistence. Do not infer the public file runs the enhanced condition. |
| S71, S72 | S71 App. A.2 pp. 21–22 coaches correction. S72 p. 23 disallows choice-time updates. Its [adapter lines 250–269](https://github.com/LUMIA-Group/habit-bench/blob/9539e1a3cab2d6d9b6fa046f87499f4b13420a40/memory_adapter.py#L250-L269) sends earlier sessions then retrieves. |
| S10 | [Temporal header and adapter](https://github.com/smshweta/merit-bench/blob/6ba67055d62400115fcfeff31691d2152408b49b/merit/memory_llm.py#L137-L155) supplies recency advice. Distinguish this from the same-content replay in Table 12. |
| S26, S02 | [No-persistence fixture](https://github.com/Gen-Verse/PAST-Bench/blob/e0211224044e4ed48333a389ecd97e8545d93972/self-evolve-tasks-v2/memory_ability/EP01_prior_case_recall/EP01_I06_control_no_persistence/task.yaml) ends in a rubric requiring prior evidence. [CUPMem templates](https://github.com/icedreamc/STALE/blob/ea7d391103a151927cd29d2f01d87597a782bdcb/cup_mem/prompt_lib/templates.py#L184-L198) prescribe invalidation categories. |
| S55, N03 | [Belief-R README](https://github.com/HLTCHKUST/belief-revision/blob/e9cec77b14e7deea9d26b3b04c41fc08ab2094e3/README.md#L3-L7) links the EMNLP edition. N03 repository tree and coarse script were sampled for identity only. |

Private analysis used Python requests, Beautiful Soup and PyMuPDF text extraction by PDF page. These are optional retrieval aids, unnecessary for numerical replay. Code listings are snapshots of HEAD by tree identifier. Original experimental releases, model wrappers and unpublished instructions remain uncertain.
