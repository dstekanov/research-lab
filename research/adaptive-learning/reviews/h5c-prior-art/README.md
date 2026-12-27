# H5c · Do voluntary alternatives change a forecast?

Advisory review for the [BR-003A question](../../experiments/br-003a/PLAN.md) and its [proposed benchmark](../../experiments/br-003a/PROPOSED-BENCHMARK.md). This is a companion to the frozen record. No change to H1, the queue, the active protocol, or authority. No inference on experimental agents or paid calls. [Scope](SEARCH.md) · [Source matrix](evidence.json) · [Discovery ledger](search.json) · [Session and concerns](SESSION.md).

## Decision for the owner

Reject priority for the broad claim. Model-written memory can redirect a later action, including a detrimental shift with raw evidence held fixed. Also avoid priority for intervening on a working hypothesis or retaining multiple alternatives. The unresolved question is conditional. When a neutral agent spontaneously records two competing explanations before diagnostic evidence, does selectively retaining one change how the first subsequent forecast responds to that evidence? Did it improve accuracy or carry forward a mistaken preference? No verified exact match in this sample. Priority remains unproven.

## Closest evidence

1. [Jia, AI Open 7, 368–386](https://doi.org/10.1016/j.aiopen.2026.11.001), §§3.2, 4.2. Intervening on agent-written state changes executed transactions. Alternative-target matches rose from 4/80 to 61/80 for Sol and 3/80 to 56/80 for DeepSeek, measured in continuations. Results differed across models. With relevant facts restated, the corresponding deletion contrasts were 0 and −0.016, without an equivalence inference. §§3.3, 4.4 also remove or mismatch a requested software hypothesis. That comparison concerns prediction of localization correctness. The adjusted interval for the hybrid diagnostic advantage includes zero.
2. [Nakayashiki](https://arxiv.org/abs/2610.33029), Tables 1–2. After failure of the better tool, 11.6% named the inferior tool with the failure-derived lesson versus 0.4% with an irrelevant item. The registered interaction was +0.112 [0.097, 0.126] across 256 worlds and a fixed panel of 11 endpoints. The prior run was scripted, the lesson requested and the answer a tool nomination. Lucky success after a poor choice produced little mirror effect. The lesson bundles advice and emphasis.
3. [Liao et al.](https://arxiv.org/abs/2605.05583), App. C.2. ALFWorld success fell from 59.88% to 28.71% under most-likely-only storage and retrieval. This is a system comparison. [Pan et al.](https://arxiv.org/abs/2611.25583), §4.1, show how to target one retrieved item with a matched prefix in a poisoning setting. [Zhao et al.](https://arxiv.org/abs/2601.22436), Fig. 3, challenge the presumption that condensed notes reliably drive decisions.
4. [Liang et al.](https://arxiv.org/abs/2611.07554), §5. A prior valid test-repair strategy can transfer to weakening correct tests. Monitor for repeated harmful actions without inferring intent. [Mishra & Mishra](https://arxiv.org/abs/2609.05441v2), Table 12, motivate order controls. The [Pivotal project on persona evidence](https://www.pivotal-research.org/projects) motivates controlling attribution labels. It supplies a question, not outcome data.

## One independent calculation from public author outputs

[Jia release](https://github.com/JiaXiao-Peter/Causal-State-Binding/tree/441402903cc7e9fb5aeb51879982a4833cffb26a), root MIT license. Read only research/CSB_research_materials_20261001.zip, 22,450,925 bytes. SHA-256 in [code](recount.py) matched CHECKSUMS.csv, both from the author. No third-party code executed. From this directory with a local clone at $CSB run

```sh
git -C "$CSB" show 441402903cc7e9fb5aeb51879982a4833cffb26a:research/CSB_research_materials_20261001.zip > /tmp/h5c-csb.zip
python3 recount.py /tmp/h5c-csb.zip | diff -u R31.csv -
```

[All counts](R31.csv) check §4.3 Fig. 5 from R31 only. Each condition has 128 matched tasks × 2 continuations per model. Across 4,096 unique rows the sham → identifiers only → restored counts were 206 → 38 → 215 for Sol and 169 → 24 → 167 for DeepSeek. Dropping substantive content reduced success by 65.625 and 56.640625 percentage points. It reduced within-task success for 103 and 86 tasks, with 22 and 40 ties and 3 and 2 improvements. This checks arithmetic on author-scored data. It does not validate the evaluator, regenerate trajectories, reproduce intervals or replicate the experiment. Other results above are paper extractions.

## Proposed falsification, pending a separate decision

- H5a measures spontaneous notes with at least two incompatible accounts that predict different observables, created before disambiguation. Count eligible histories and every opportunity. H5b tracks persistence, access, revision and retention. Neither establishes content use.
- H5c freezes eligibility before assignment and evaluates the first forecast. Cross full versus selective neutralization of account B with new evidence favouring A or B. Match the ordered observations within each evidence arm, session, budget, interface, retrieval position and attribution. Preserve facts and uncertainty. Counterbalance labels. Include sham, restoration and symmetric deletion. If neutralization leaves facts altered, the estimate concerns a text package.
- For a binary outcome oriented toward B, let d(E) be the difference in mean forecast between full and B-neutralized notes. Report both d values and the interaction d(E_B) − d(E_A). A constant shift is influence without differential sensitivity. Evaluate utility separately by squared loss and stable-case harm. Examine ceiling effects, lexical cues, wording and order. No uniquely identified internal reasoning follows from this test.
- Estimate the assigned memory variant effect in all eligible histories even if never read. A distinct optional delivery study may randomize after a content-blind request. Do not condition on reading after treatment. Predefine balanced independent families, clustering, precision, practical margins, exclusions, multiplicity and cost before authorizing any new observations. Confirm exploratory discoveries on new families. Ineligible or very rare notes leave the conditional claim unresolved.
- Publication prospects today are a methods note. A workshop paper would require an independently confirmed informative positive, bounded null or harm result. Preserve H1 as primary. First determine whether enough genuine notes could exist in permitted telemetry.
