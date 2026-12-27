READY

## Owner brief

Excluding updates immediately after oddballs makes the estimated effect 8% larger, but restoring them preserves the original finding. We still cannot tell whether the difference is large enough to matter in practice. I recommend concluding BR-002, reporting both estimates whenever this result is reused, and keeping the original numerical discrepancy open. Further analysis of these same 39 people has diminishing value.

## Evidence and uncertainty

### Has the original decision changed?

The qualitative conclusion survives. The reporting decision has changed. We now have quantitative evidence that the exclusion affects the estimated magnitude, so reporting the original estimate alone would conceal a meaningful source of uncertainty.

| Question | Finding | Decision |
|---|---|---|
| Does context change the direction of the surprise effect? | Both context-specific directions survive restoration | Retain |
| Does exclusion increase the estimated interaction? | +0.053204, 95% CI [0.032308, 0.074101] | Supported in this sample |
| Does the increase exceed +0.07? | The interval crosses the threshold | Inconclusive |
| Is the published numerical result reproduced within tolerance? | t(38) = 9.984590 versus 9.9 | Retain BR-001 CONCERN |
| Does the evidence establish a recovery or memory mechanism? | Several explanations remain compatible | Unresolved |

The [frozen plan](PLAN.md) requires reporting both masks when practical stability has not been established. That requirement remains in force.

### Reproduction, exploration and confirmation

**Computational reproduction.** BR-001 recovered the original qualitative finding. Its reproduced interaction mean and SEM passed their numerical criteria, while the primary t statistic missed its tolerance by 0.034590 beyond the permitted difference. The [parent referee](../br-001/REFEREE.md) correctly preserved that concern. BR-002 reproduced the saved parent baseline before extending it.

**Exploration.** BR-002 quantified the effect of restoring 1,319 previously excluded updates while preserving participant pairing, block boundaries and full-session predictors.

| Estimate | Original exclusion | Restored |
|---|---:|---:|
| Interaction | 0.714766 | 0.661562 |
| Changepoint surprise slope | 0.384463 | 0.382203 |
| Oddball surprise slope | −0.330303 | −0.279359 |
| Eligible updates | 17,089 | 18,408 |

The change was positive in 31 participants and negative in eight. All 39 retained their individual interaction sign. Leave-one-participant-out means ranged from +0.047609 to +0.057103. The oddball slope accounts algebraically for approximately 96% of the mean change.

The [independent audit](AUDIT.md) and [referee](REFEREE.md) establish close numerical agreement using different optimization approaches. The paired mean differed by less than 5 × 10⁻¹⁰ between implementations. Both used the same underlying observations and scientific assumptions.

**Confirmation.** No independent participant sample has been tested. The two implementations strengthen computational confidence. The 100 deletion masks characterize sensitivity conditional on the observed sample. Neither increases the number of independent participants beyond 39.

### Selection, circularity and neglected nulls

**The exclusion changes which behavior is measured.** The original rule removes 14.33% of eligible oddball-condition updates. Under the restored fit, circular residual loss was 0.086171 on restored rows and 0.049233 on other oddball rows. This difference is compatible with systematic correction, greater variability, predictor composition or model misspecification. Neither mask has been established as the uniquely valid measure of learning.

**The simple sample-size explanation loses support.** Across 100 matched random deletions, the mean shift was +0.000391 and the largest absolute shift was 0.022107. None reached the observed +0.053204. The exact 95% interval for the simulated exceedance fraction was [0, 0.03622]. Random deletion leaves behavioral history and prediction-error distributions unmatched.

**The practical threshold is exploratory.** The ±0.07 margin was proposed after observing BR-001 and lacks independent behavioral calibration. Freezing it before BR-002 protected the decision rule from subsequent adjustment. Its scientific importance remains uncertain. The paired interval excludes zero but crosses +0.07. The small p value cannot settle the practical decision.

The margin also belongs to the implemented centered ±0.5 context coding. Equivalent ±1 coding would change the coefficient scale while preserving its t statistic.

**Several negative findings deserve equal prominence.**

- Restoring the excluded observations did not eliminate the interaction or reverse either group-level context slope.
- The interaction SEM changed little, from 0.071587 to 0.071412.
- Eight participants showed changes in the opposite direction.
- Restoration did not explain the published t discrepancy.
- Independent optimization did not identify a numerical explanation for the sensitivity.

The [original article](https://raw.githubusercontent.com/elifesciences/elife-article-xml/master/articles/elife-46975-v2.xml) already described qualitative robustness to inclusion. The [authors’ analysis](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/blob/ed500ff28129c7d9a021fe167782bc07ebf7c23d/nassarBrucknerFrank2019_analysis.m), lines 311–322, already acknowledged increased residual variability and larger coefficients under exclusion. BR-002 adds the paired magnitude, uncertainty and matched deletion comparison. Claims of broader novelty would exceed the evidence.

### Strategic risks

The principal risk is repeatedly deriving new hypotheses from the same participants and interpreting successive positive findings as accumulating independent support. The retrospective event-rate calculation, shared preprocessing conventions and outcome-informed choice of follow-up questions compound that risk.

The proposed directional correction score also requires care. Consecutive movements share an intermediate position, which can induce apparent reversal even without a dedicated recovery process. A future design would need to address this mathematical dependence alongside matching coverage, serial structure and the delayed control.

No result here establishes prospective predictive validity, memory retrieval, a general learning mechanism or an agent memory policy.

## Recommendation

**Conclude BR-002 as a completed exploratory sensitivity study. Retain both estimates and their paired uncertainty as a standing reporting requirement.**

The ranking weighs the expected information gain against the cost of each action.

| Rank | Action | Expected information and cost |
|---|---|---|
| 1 | Preserve both masks and conclude this analysis | Immediate reporting improvement at minimal additional cost. Captures the actionable result already obtained. |
| 2 | Revisit BR-001 if original unrounded estimates or comparable MATLAB output become available | Potentially decisive for numerical fidelity. Low incremental analysis cost once suitable evidence exists. |
| 3 | Consider a separately approved directional correction study | Could distinguish systematic reversal from undirected variability. Estimated half an analyst day and up to 30 local CPU minutes. Remains exploratory. |
| 4 | Consider independent confirmation with a justified practical margin | Highest potential value for generalization, with substantially greater acquisition and design costs. No suitable independent sample is established here. |
| 5 | Extend random deletions or repeat alternative fits on the current sample | Low incremental decision value. Additional precision about the existing simulation would leave the central scientific uncertainties intact. |

The [directional correction proposal](IDEAS.md) is the strongest optional exploratory child. Its value depends on whether the owner would actually change a subsequent modeling decision following a positive, negative or inconclusive result. It should remain a proposal pending that decision and separate authorization.

**Concrete stopping reason.** The approved comparison is complete, its independent numerical checks passed, and the frozen decision rule has delivered an actionable reporting requirement. Additional random masks cannot resolve practical importance, identify the behavioral mechanism or supply independent participants. Changing the threshold after seeing this interval would introduce a new selection problem.

Stop the current analysis while preserving the unresolved practical question. Reopen numerical fidelity only upon receipt of evidence capable of resolving the original discrepancy. Reserve confirmation for independently justified criteria and untouched observations.

**Verification and provenance.** Codex performed this strategy review using local shell utilities and Python 3.11.9 standard-library JSON and SHA-256 checks. All 29 supplied context files matched the private input manifest. I checked the saved [execution](results.json) and [audit](audit.json) paired estimates directly. The [source manifest](../br-001/ARTIFACTS.md) preserves the versioned external links, hashes and original retrieval commands. No external retrieval, behavioral refitting or subsequent experiment was performed. A more specific model identifier and inference cost were unavailable.

This recommendation grants no authority for additional runs, spending or publication.
