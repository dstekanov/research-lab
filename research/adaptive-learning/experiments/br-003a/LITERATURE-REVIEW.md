# When should an agent change its mind?

## Scope and priority

**RQ11 — Emergence of Autonomous Belief Revision.** Can an LLM agent learn when to revise a belief by interacting with persistent memory under a generic objective, without a programmed strategy or cognitive prompt? The primary target is condition C. Evidence for individual ingredients is substantial. The closest studies leave open how much selective updating can be attributed to control of a durable store when history, guidance and budget are held fixed.

This is a structured review, not an exhaustive census. The [frozen plan](PLAN.md), [search log](SEARCH-LOG.md), [72 retained records](EVIDENCE-MATRIX.json) and [coverage counts](coverage.json) distinguish papers inspected at methods and results level from abstract-only context. Each S-number maps to a version, source location, status and qualification. [Detailed comparisons](RELATED-WORK.md) cite the closest passages. Findings below describe published or posted work. No behavioural model study was run here.

## Which distinction survives the human evidence?

In the [cannon experiment S11](https://elifesciences.org/articles/46975#fig2), people gave surprising errors more weight when the source could jump, and less when a rare outcome could be uninformative. They received an explanation and visible-source training in each condition. The target became hidden later. [BR-001](../br-001/README.md) recovered the direction in those same data and retained a discrepancy in the primary test statistic. The newer [colour task S07](https://pmc.ncbi.nlm.nih.gov/articles/PMC13590411/) also explained the generating structure. Pupil and EEG covariation with behaviour supports an association with state transitions, subject to the indirect nature of arousal measures. Neither task tells us whether a learner can discover that outliers and jumps are both possible.

Volatility, surprise and uncertainty resolve different questions. An unexpectedly large error can be reliable evidence of movement or unreliable evidence about the old source. An uncertain prior changes what counts as surprising. S15 relates learning to estimated volatility. In S06 the pattern associated with separating a new event depended on the precision of predictions. Human estimates are noisy, and a neurological correlate alone cannot select an engineering policy. The S23 review connects structure learning to the choice of which observations belong together.

## Which prior belief is eligible to change?

- In [S12, Algorithm 1](https://arxiv.org/pdf/0710.3742v1#page=3), a posterior distribution over elapsed time since the latest change is updated as data arrive. S13 also learns hazard, while S14 approximates adaptive behaviour with several simple error-driven rules. A competitive simple control is scientifically informative.
- [S20](https://elifesciences.org/articles/23763) allocates evidence probabilistically to latent causes. Reassigning responsibility can protect an old association. The contextual inference account in S19 makes a related distinction between changing a memory and changing its expression. S21 models recovery with recruitment and reactivation. An apparently recovered answer is compatible with a preserved old trace, a retrieved example or fast relearning.
- S37 evaluates explicit detection across gradual, abrupt and recurrent concept drift. S38 studies exploration under continual reward and dynamics shifts. In interactive tasks, choices can change the stream the learner encounters. S28 illustrates why performance on exogenous shifts may transfer poorly to opponents that respond. Separate an exogenous primary test from action-dependent acquisition.

A high priority falsifier follows. Two histories can be identical through the first violation while the futures diverge. Until informative evidence arrives, the world generating one specific continuation may be unknowable. A change in the probability assigned to several worlds can be rational even if the last decision stays the same. Testing immediate correct world classification would reward cues or luck.

## What does storing experience buy?

Memory can preserve evidence, save computation, change how evidence is presented, or support a learned policy. Those possibilities have different empirical tests.

S16 models different pathways for episodes and regularities. In S70 differentiation emerges during meta-learning. S22 and [S05](https://pmc.ncbi.nlm.nih.gov/articles/PMC13447824/) model reconstructed memories and the influence of prior knowledge. S18 concerns biological reconsolidation following retrieval. It gives no basis for equating a file rewrite with biological reconsolidation. In sequential parameter learning, S17 protects weights whereas S39 refreshes features. Preserving earlier success and retaining the ability to learn constitute distinct goals.

In textual memory, S01 reports that retaining trajectories can match selective management and outperform compulsory compression. S03 limits cross-task interference by routing skills, including a labelled family variant. S04 preserves which branch or speaker licenses a statement, and S68 designs relational scope into memory. S33 finds a benefit in search economy without corresponding evidence of better answers. These studies motivate measuring storage cost, evidence loss and exception spillover separately. Consolidated semantic memory need not improve revision, and successful recovery need not require a rewrite.

## What do agents do without being asked?

[ContReAct S24](https://arxiv.org/pdf/2509.21224v1#page=4) reports self-directed inquiries in open-ended cycles. The prompt frames proactive exploration, previous messages persist and the end of each cycle is framed as a note. In [S25](https://arxiv.org/pdf/2611.12412v2#page=9) some agents used ostensibly private scratch space in a way that linked results across agents. A small recheck cue substantially affected access. This evidence makes initiative plausible while leaving the reliability of revision unresolved. S50 also reports coordinated behaviour under an architecture that supplies planning and reflection. Agent functionality can organize itself within designed constraints.

Self-directed information acquisition has several meanings. S48 trains API selection from demonstrations and self-supervision. S56 trains a search agent. S58 and S57 supply intrinsic exploration or prediction rewards. S67 explicitly directs research agents to reassess hypotheses and explore evidence gaps. S69 uses pending intentions to decide when to act. All challenge a generic claim about autonomous tool use. Observing an agent collect evidence cannot by itself distinguish task utility, learned curiosity, a programmed incentive, trial and error or an intrinsic epistemic aim. Randomly vary the usefulness of optional information while pricing it equally.

S49 reports improvement with a directed feedback loop. S54 finds that attempts at intrinsic correction can hurt reasoning. Task difficulty, feedback quality and extra opportunities differ, as the S63 review cautions. S47 uses a feedback buffer. S59 trains stepwise self-correction, and S62 reports reflective strategies emerging under reinforcement learning. A model can correct itself without a prompt because it was trained to do so earlier. Self-reported confidence is also imperfect evidence. S52 reports limits on calibration transfer and S61 describes disagreement between verbal probabilities and choices. Calibrated forecasts, actual choices and external actions are more useful together than an assertion of insight.

## What would persistence add to known work?

S46 and S51 already concern dynamic management. S44 evaluates streams and S40 proposes separating memory-state change from management-policy change. S53 demonstrates skill reuse in another world. S60, S36 and S66 train an updater, estimate context-sensitive utility or require falsification checks. Even a frozen task model can receive help from a separately optimized subsystem. S45 and S41 illustrate the distance between long-history question answering and using a fact to act. S02, S10 and S35 sharpen that concern with stale facts, evidence order and implicit updates.

[DejaVuBench S71](https://arxiv.org/pdf/2612.10884v1#page=22) already allows optional file operations under changing policies and includes temporary exceptions in a companion suite. Its guidance explicitly teaches verification, correction and separation of durable and temporary information. [ScrambleToolBench S64](https://arxiv.org/pdf/2608.02358v1#page=7) already combines hidden mappings, transient faults and changing mappings. Hypotheses have predefined fields and the system reinserts them. [HABIT-Bench S72](https://arxiv.org/pdf/2610.24520v2#page=7) already addresses weak evidence, habit changes and exceptions, with varying information and token budgets. Neither persistent files nor the general ability to act on changing information is a new research direction. The remaining target is the attribution of *selective* revision to an agent's own persistent actions, conditional on controlled access.

## What could count as emergence?

| Observation | Defensible inference | Alternative still live |
|---|---|---|
| Uninvited useful edit at first opportunity | Spontaneous expression under the tested interface | Pretraining, post-training, provider instructions or a suggestive tool name |
| Improved accuracy on the same stream | An agent can use accumulated information | Retrieval of an answer, position or in-context learning |
| A benefit selectively disappears when prior agent notes are removed while raw evidence stays fixed | Behaviour depends on those notes under the intervention | A note compressed facts or acted as a prompt, without learning a general rule |
| Later unseen families benefit from prior experience relative to matched unrelated experience and resets | Evidence consistent with transfer mediated by accumulated state | Earlier experience may elicit an existing strategy or provide demonstrations |
| A new cognitive ability was acquired | Requires stronger evidence about initial capacity and training history | Fixed black-box deployment alone cannot support this claim |

S42 illustrates why contamination audits can be informative without establishing absence of prior exposure. S43 warns that apparent emergence can depend on the chosen score. Distinguish a continuous change in predictions from a threshold crossing, and distinguish experience-dependent changes in the agent-plus-store system from changes in the underlying model. New facts, a new external artifact and a newly acquired cognitive strategy are three distinct outcomes.
