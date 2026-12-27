# BR-002 · How much does excluding post-oddball updates matter?

**Excluding 1,319 updates increased the estimated interaction by 8.04% relative to restoring them.** The original estimate was 0.71477 and the restored estimate was 0.66156. The behavioral pattern in [BR-001](../br-001/README.md) survived. People gave errors more weight as surprise increased in changepoint blocks and less in oddball blocks.

[Standalone report](report.html) · [Frozen plan](PLAN.md) · [Results](RESULTS.md) · [Group data](results.json) · [Reproduce](REPRODUCE.md) · [Review](REFEREE.md) · [Strategy](STRATEGY.md)

![Paired interaction difference 0.0532 with 95% interval from 0.0323 to 0.0741, crossing the upper practical margin](shift.svg)

The paired interval excludes zero but spans the +0.07 margin proposed after BR-001. **Practical importance remains inconclusive.** These 39 participants provide evidence of an increase. The size of that increase is consistent with either practical stability or material inflation under the exploratory rule. Report both estimates.

## Why the selection matters

The [authors](https://elifesciences.org/articles/46975) describe a plausible ambiguity. A movement after an unusual shot might reflect a return to an earlier position. Their analysis excluded the update in response to the observation immediately following an oddball. We restored those rows without changing the historical estimates of surprise, centering, sample or fitter.

[Matched deletions](controls.svg) test what happens when the same number of observations is removed at random in each participant and block. None of the 100 simulated shifts was as large in absolute value as the observed shift. The simulation has limited precision. The exact 95% interval for that fraction reaches 3.62%. Temporal dependence and the mix of observations can still matter.

## Scope and provenance

This is exploratory reanalysis of the original sample. An independent Codex context reconstructed the primary calculation with different code on the same archive. AI assistance covered planning, implementation, numerical checks and reporting. No independent human review or new empirical sample is claimed. The [original numerical discrepancy](../br-001/REFEREE.md) remains open.

- [Scout](SCOUT.md) and [source and output inventory](ARTIFACTS.md)
- [Independent procedure](INDEPENDENT.md), [independent aggregates](audit.json) and [methods review](AUDIT.md)
- [Scientific assessment](ASSESSMENT.md), [referee](REFEREE.md) and [candidate branches](IDEAS.md)

All reported behavioral numbers trace to [results.json](results.json) through the [analysis record](RESULTS.md). The simulation draws characterize selection sensitivity. Only participants contribute to human-sample inference.
