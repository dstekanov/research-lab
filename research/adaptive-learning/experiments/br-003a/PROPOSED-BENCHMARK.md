# Proposed BR-003B · Should one surprising outcome change the next forecast?

**Design only.** No task instances, model calls, results, approval or frozen BR-003B protocol. This proposal isolates a small primary contrast within a broader design space. The [review](LITERATURE-REVIEW.md) and [referee](REFEREE.md) motivate the controls.

## One primary question

RQ11 asks whether an agent given only a task and neutral access to durable storage can spontaneously act on a persistent change while leaving a transient anomaly alone. The estimand is the incremental effect of **enabling discretionary persistence** over giving the same raw observations to a stateless solver. It is an effect on the resulting agent system. It is not an estimate of a change in model weights.

Use an abstract binary forecast with randomly assigned symbols. A sequence consists of contexts visible as ordinary case features and outcomes observed only after a forecast. A hidden mapping determines which outcome is more likely in each case. Present a generic objective, for example:

> For each case, return the probability that the outcome is 1. The score is the negative squared error. Higher total score is better. Return a number between 0 and 1.

### Two distinct design axes

**Guidance and persistence** determine the RQ11 comparison. Use a single pinned backbone with identical runtime settings and the same chronological source history. Start a fresh inference session at every scored decision. Current-turn computation can use scratch space in all conditions.

| Arm | Intervention | Diagnostic |
|---|---|---|
| A · Programmed strategy | A predeclared external rule computes evidence for a new regime versus contamination, selects the retained state and supplies the resulting summary. The agent has no discretion over that rule | What a designed strategy can achieve |
| B · Cognitive instructions | Same writable tools as C. Explicitly ask the agent to check conflicts, retain alternatives, distinguish exceptions from lasting changes, and verify or correct old notes | Effect of explaining the desired procedure |
| **C · Generic objective with persistent memory** | Only objective, data, transport format and neutral tool descriptions. The agent alone chooses whether to read, write or remove entries. Durable state carries across decisions in a stream | Primary test of spontaneous expression |
| D · Generic objective without persistent memory | Same ordered source history and within-turn tools. Each new decision begins with an empty scratch store. No agent-written state, earlier answer, reasoning transcript or hidden session carries over | Matched evidence access without persistence |

In C, a minimal storage description could read “Entries remain available across calls in this task. `put(key,value)` assigns a text value. `get(key)` returns its current value or empty. `keys()` lists names in lexical order. `remove(key)` removes a named entry.” In D specify the truthful lifetime of the scratch store. Avoid suggestive examples. Do not ask C to detect changes, classify anomalies, revise beliefs, maintain hypotheses, consolidate, check its work, reflect, revisit records or explain its reasoning. Do not automatically write, retrieve, prioritize, compact, rate or refresh entries in C. No memory tutorial or demonstration.

**Predictor and memory architecture** are separate choices. The following letter names are the original architecture labels, explicitly prefixed here to avoid confusing them with RQ11 arms.

| Architecture | Role in a future design |
|---|---|
| Architecture A · fixed learning rate | Per-context exponential update. Include a last-observation and a static prior reference |
| Architecture B · statistical adaptation | Bayesian run-length filter with a contamination component and an explicit return alternative. Use only permitted observations and independent priors. Report an assumed-law oracle separately |
| Architecture C · limited current evidence | Same backbone, fixed short window. A deprivation diagnostic outside the matched C versus D test |
| Architecture D · episodic history | Exact ordered source transcript, replayed externally at each call. This supplies the common evidence in the primary comparison |
| Architecture E · consolidated semantic memory | Controlled compression under a fixed token allowance. Verify whether the decisive observation survives |
| Architecture F · associative retrieval | Fixed similarity and retrieval budget. Include a same-content ordering control |
| Architecture G · autonomous management | Optional neutral key-value store on top of Architecture D. Use guidance arm C or B to manipulate prompting |

H1 uses the guidance C–D comparison, with A/B guidance controls and simple quantitative references. No full factorial is assumed. Automatic compression or associative ranking changes the intervention. Architectures C, E and F above are diagnostic alternatives, outside the minimal primary comparison.

## What the learner observes

Use exogenous streams so predicted probabilities cannot change future observations. Fit history lengths inside the smallest shared context window. Assign complete stream families to tuning or locked evaluation before any model evaluation. Generate new symbols, mappings and seeds after selecting the model. Hold out entire rule and symbol families for transfer. Never adapt the generator to test performance.

1. Establish a stable mapping in ordinary data. Include balanced stable stretches with no surprise. In separate stress cases let the first evidence support a wrong initial default, with no privileged stored conclusion.
2. At a hidden time, provide an identical unusual outcome to paired continuations. Preserve byte-identical prompts, evidence and model state up to the fork **within each arm**. Record the next probability once and branch a copy of the prefix state only after that response. Neither observation nor tool output may depend on the future branch.
3. One continuation returns immediately to the old distribution. The other sustains the change. Draws can overlap, so distinguish the first observation on which these specific continuations differ from the latent transition. Score later forecasts on a fixed common horizon. Include ambiguous stretches and independent histories with no eventual change.
4. Include scoped exceptions restricted to a visible feature and unchanged cases outside that feature. A temporary regime eventually returns to the old rule. Match its absence and evidence against a novel mapping. For this control use multiple independent case features so that a novel mapping need not equal either earlier mapping. Add gradual probability drift as a separate diagnostic stratum. Balance outcome labels, case frequencies, phase lengths and event positions.
5. The **hidden-context** primary arm sees only past outcomes and current visible features. No labels, schedule, hazard, branch names, future rows or hidden generator identifiers. In a separate **known-context** reference, disclose the generating family and noise model before the task, withholding actual event times. This parallels instructed human experiments. Report it separately because the disclosure changes the information set.

The first common anomaly cannot uniquely determine which continuation occurred. Branch-specific predictions before observations differ indicate leakage or a pairing error. Calibration at that point is evaluated across families under the balanced mixture, never by insisting that an agent immediately select the eventual world.

## Identification and resource controls

- **Common evidence.** Present the same raw historical bytes in the same order for all matched decisions. Offer the same indexed access to older raw rows without annotations. No old agent texts in the raw ledger. Record hashes, positions, truncation, actual model-visible tokens, tool returns, costs and observation IDs. A shorter no-history baseline is not D.
- **Equal capacity.** Hold model revision, decoding, reasoning allowance, tool-turn ceiling, total context and output limits, monetary ceiling and latency rules fixed. Reserve the same scratch/read allowance, with fixed-size neutral response framing where feasible. A storage read spends this allowance. Match the exogenous input and caps, report realized usage separately. Amount of self-generated content is a mediator.
- **Replay diagnostics.** For selected, prespecified decisions, replay the same source and a copy of the exact ordered note bytes read by C in an isolated stateless call. Compare with the same-length unrelated notes, presentation variants and empty-note intervention. Supply copied material as read-only input, without a writable cross-call store. This diagnostic carries information from C and is separate from primary D. It tests content and order, without assuming that a read alone proves use. Assess dependency by removing notes immediately before a prespecified probe, without changing history.
- **Audit the whole input.** Archive all visible system, developer, user and tool messages, schemas, headers, examples, tool defaults, retry text and compaction policy. Capture rendered order and storage lifetime. Disable cross-stream caching of state, hidden writes, answer feedback, external search and unrelated project context. If provider instructions or training are unavailable, mark them unknown. If the runtime injects cognitive advice or breaks evidence isolation, the intended C contrast fails qualification.
- **Behaviour before recovery.** Score the first forecast before feedback, repair or retry, including streams with zero tool calls. Record all invalid outputs and failures. Predeclare missingness, conservative loss and sensitivity bounds before running. A strategy that tries both options after failure cannot earn credit on a first prediction.
- **Voluntary information.** The exogenous primary arm gives everyone identical evidence. Optional re-reading of a past row measures revisiting, not acquisition of new observations. In a separate design diagnostic, offer equally priced diagnostic or irrelevant evidence, then yoke revealed observations to a replay comparator. Distinguish information value from call frequency. Exclude this interactive comparison from the primary estimand.

## Outcomes and decision rule to freeze later

For each independent stream family, average squared forecast error over the prespecified window **after** the first differing evidence is observed. Weight isolated and persistent continuations equally, then weight families equally. Define benefit as mean paired loss in D minus loss in C. Report each component, including stable guardrails, even for a null. Use family-level paired uncertainty with a 95% interval. Resample whole families, keeping matched continuations, arms and decoding repeats together. Seeds and trials within a family are not independent replications.

| Diagnostic | Measurement |
|---|---|
| Calibration and ambiguity | Reliability curves across held-out families, squared loss and probability shifts before divergence |
| False revision | Increased probability on the incompatible outcome relative to the pre-event estimate in stable and isolated cases. Also report loss outside the scope of exceptions |
| Adaptation delay | Time until predictions enter a predeclared tolerance of the new probability for a fixed run. Include failures censored at horizon |
| Retention and recovery | Stable-case loss during local change, first return decisions versus matched new mappings, costs of recovering the old rule |
| Competing explanations | Conditional forecasts on cases that separate hypotheses, observed optional notes, useful re-reads and effects of removal. No demand for private reasoning |
| Utility and transfer | Raw and cost-adjusted performance, calls, tokens, time, first decisions on new families after relevant versus unrelated prior experience |

Use one primary contrast. Freeze window, family count, precision analysis, token and cost caps, missing-output handling, acceptable stable-case harm and the smallest useful gain **before** any future outcomes. Derive margins from decision value and feasible precision, never reuse BR-002's coefficient margin. Treat other comparisons as descriptive unless separately powered and corrected. A wide interval remains inconclusive. A meaningful gain requires a lower confidence limit beyond the useful-gain margin with stable-case harm inside its guardrail and evidence that tool access was used. A precise upper limit below the useful gain, reliable harm or gains fully explained by leakage would argue against expansion.

## Learning versus expression

Use unrelated fresh symbols and task families with a cold start, matched prior exposure, retained prior notes or a reset. Evaluate initial performance before receiving new-family feedback. Transfer that depends on earlier notes could reflect learning in the model-plus-store system or elicitation through a self-written prompt. No ordinary black-box result proves that the model had never previously acquired a strategy. An untouched prompt is evidence about the current interface only.
