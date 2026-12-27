READY

# BR-002 · Selective exclusion increases the estimated interaction, with practical importance unresolved

## Claim to evidence

**Excluding post-oddball updates increases the estimated context interaction in the original sample.** The evidence supports this directional finding. The stronger hypothesis of an increase of at least 0.07 coefficient units remains inconclusive under the [frozen plan](PLAN.md).

I assessed the [execution report](RESULTS.md), [implementation](sensitivity.py) and [aggregate results](results.json) against the approved exploratory design, the primary article and the authors’ analysis code.

### Selection and paired estimates

The comparison preserves the 39 participants, full-session predictors and block boundaries. Restoring 1,319 updates increases the eligible sample from 17,089 to 18,408. These exclusions account for 14.33% of otherwise eligible oddball-condition updates. The 9,204 changepoint updates remain unchanged.

| Estimate | Original exclusion A | Restored B | A − B |
|---|---:|---:|---:|
| Context interaction | 0.714766 | 0.661562 | +0.053204 |
| Changepoint surprise slope | 0.384463 | 0.382203 | +0.002261 |
| Oddball surprise slope | −0.330303 | −0.279359 | −0.050943 |

The paired mean difference was **+0.053204**, with a 95% confidence interval of **[0.032308, 0.074101]**, paired t(38) = 5.15432 and two-sided p = 8.19 × 10⁻⁶. The estimated increase equals 8.04% of the restored interaction.

Several observations strengthen the directional interpretation.

- Thirty-one participants showed an increase and eight showed a decrease. The median difference was +0.042990.
- Leaving out one participant at a time produced means between +0.047609 and +0.057103.
- All 39 participants retained their individual interaction sign across masks.
- Approximately 96% of the mean contrast change is accounted for algebraically by the more negative oddball slope. Shared regression terms allow the changepoint slope to change slightly despite identical changepoint rows.

The last observation describes the fitted coefficients. It does not establish a psychological mechanism.

### Practical importance and counterevidence

The paired interval excludes zero but includes +0.07. Its upper endpoint exceeds the proposed threshold by approximately 0.0041.

Under the frozen rule, material inflation and practical stability are both unresolved. Material attenuation is inconsistent with the interval. The point estimate falls below the proposed threshold, and even the largest leave-one-out mean remains below it. Neither observation establishes practical stability.

The [original proposal](../br-001/IDEAS.md) chose 0.07 after observing the BR-001 estimate, approximately one tenth of that estimate. The threshold has no independent behavioral calibration. Its usefulness is limited to the stated exploratory decision.

The restored model provides substantial counterevidence against a stronger claim that the exclusion creates the qualitative interaction.

| Restored estimate | Mean | 95% CI |
|---|---:|---:|
| Interaction | 0.661562 | [0.516996, 0.806127] |
| Changepoint surprise slope | 0.382203 | [0.284111, 0.480294] |
| Oddball surprise slope | −0.279359 | [−0.378282, −0.180436] |

Both context-specific directions survive restoration. The interaction SEM also changes little, from 0.071587 to 0.071412. The observed sensitivity primarily concerns the estimated magnitude.

### Comparison with alternative explanations

**Reduced sample size alone.** The 100 randomized deletion masks preserve deletion counts within each participant and oddball block. Their mean C − B difference was +0.000391, with SD 0.007598 and central 95% empirical range [−0.013165, 0.015396].

I reconstructed all 100 differences from the saved arm means. The largest absolute difference was 0.022107, well below the observed 0.053204. None reached the observed magnitude. The exact 95% binomial interval for the simulated exceedance fraction was [0, 0.03622].

This weakens an explanation based solely on losing the same number of randomly chosen observations. The comparison is conditional on these participants, blocks and sampling rules. It does not constitute independent population evidence or establish a zero tail probability.

**Distinctive post-oddball behavior.** Under the common restored fit, mean circular residual loss was 0.086171 on restored observations and 0.049233 on other oddball observations. The restored rows have approximately 75% higher loss. This supports the observation that the regression fits those rows less well. The loss can reflect systematic prediction error as well as dispersion.

**Recovery, memory and model specification.** Random deletion does not match surprise, prediction error, serial dependence, movement incidence or proximity to unusual outcomes. Consequently, the analysis cannot distinguish corrective movement, memory-based return, changing uncertainty and regression misspecification. The exclusion could improve measurement of a narrower learning construct while changing the estimand. Neither mask has been established as the uniquely correct measure of learning.

### Numerical and computational qualifications

The execution aggregates report complete convergence for both parameterizations across A, B and all 100 controls. Two concentration estimates reached the upper bound in each set of 39 fits. No coefficient bounds were reached. This supports computational consistency while leaving some sensitivity to the concentration constraint possible.

The original numerical concern remains open. The [BR-001 referee report](../br-001/REFEREE.md) documents t(38) = 9.984590 against the published 9.9, exceeding the frozen tolerance of 0.05. Independent BR-001 implementations agreed closely with each other. Restoring observations produces t(38) = 9.264036 and supplies no explanation for the original discrepancy.

The available assessment packet contains neither the original behavioral archive nor the independent BR-002 recalculation. I could verify aggregate arithmetic and inspect the implementation, but could not independently verify participant pairing, trial-level reconstruction or mask digests. Those remain separate audit responsibilities under the approved plan.

## Prior work

The directly relevant primary work is Nassar, Bruckner and Frank (2019), [*Statistical context dictates the relationship between feedback-related EEG signals and learning*](https://doi.org/10.7554/eLife.46975).

Three distinctions establish the contribution of BR-002.

1. **The qualitative interaction was already reported.** Figure 2 and its supplement describe opposite effects of surprise on updating across the two contexts.
2. **The restoration check was already reported.** The behavioral methods explain the difficulty of separating learning from return to a previous location and state that including the affected observations preserves the main results.
3. **The direction of coefficient sensitivity was already recognized.** The [authors’ analysis, lines 311–322](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/blob/ed500ff28129c7d9a021fe167782bc07ebf7c23d/nassarBrucknerFrank2019_analysis.m#L311-L322), records higher post-oddball residual variability and larger fitted coefficients following exclusion.

These observations are mutually compatible. The published qualitative conclusion can survive while the estimated interaction changes appreciably.

### Coefficient scale

The article describes condition coding as +1 and −1. The [MATLAB implementation](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/blob/ed500ff28129c7d9a021fe167782bc07ebf7c23d/nassarBrucknerFrank2019_analysis.m#L233-L292) constructs a logical changepoint indicator and applies mean centering. BR-002 follows the latter convention.

With balanced full-session contexts, the resulting values are +0.5 and −0.5. The interaction therefore represents the full difference between the two surprise slopes. The saved separate fits confirm this interpretation to numerical precision.

Literal ±1 coding would halve the corresponding interaction coefficient under an equivalent reparameterization. The proposed 0.07 margin belongs to the implemented scale. This distinction matters for reuse and comparison with other implementations. It does not explain the historical t discrepancy because a simple coefficient rescaling preserves its t statistic.

### Novelty and importance

The defensible contribution is an incremental quantitative sensitivity analysis. The supplied primary evidence does not provide the paired difference with its uncertainty, participant-level directional consistency, leave-one-out range and matched within-block deletion comparison together.

The analysis is useful for deciding how to report effect magnitudes when reusing this dataset. It provides little additional evidence for the existence of the original qualitative interaction and no independent replication in new participants.

The software benchmark analogy mentioned in the [scout report](SCOUT.md) supplies no direct evidence about human behavioral updating or this particular selection rule. I assign it no weight in the scientific conclusion. The available evidence supports novelty relative to the inspected primary materials. It cannot establish broader publication priority.

### Reference resolution and provenance

I used the supplied local primary materials and verified every file against the private input manifest. No external retrieval was performed during this assessment.

| Evidence | Version or SHA-256 |
|---|---|
| [Publisher XML v2](https://raw.githubusercontent.com/elifesciences/elife-article-xml/master/articles/elife-46975-v2.xml) | `81013f183e820c6d9345fc23ce50bca58cb3775c18cdf95dc8a1de3dee5b8584` |
| [Authors’ MATLAB analysis](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/blob/ed500ff28129c7d9a021fe167782bc07ebf7c23d/nassarBrucknerFrank2019_analysis.m) | `89469e629a20f4f99b0feed60ac3dc2dfd1e56bf73ce75de7af195b9bfc2a0a5` |
| [Frozen BR-002 plan](PLAN.md) | `2bb3f4470e681b3958daed38718e0827e6a77cde276210e1f6d0814597c34588` |
| [Execution aggregates](results.json) | `29eac3833eb6134bf80c959fa61709faa2e1376763500d72707a9f18c0a043e9` |
| [Implementation at E1](https://github.com/dstekanov/research-lab/blob/c18208ebc2e303a1c50c9716c1b9ad3fbaede53e/research/adaptive-learning/experiments/br-002/sensitivity.py) | `22eaecb8e01a3b0788bd270762a7c8d339dbe7bc98d79b85c262f2c532c3a30d` |

The [source manifest](../br-001/ARTIFACTS.md) resolves the original [publisher XML v2](https://raw.githubusercontent.com/elifesciences/elife-article-xml/master/articles/elife-46975-v2.xml), the authors’ repository commit `ed500ff28129c7d9a021fe167782bc07ebf7c23d`, [Dryad version 43267](https://datadryad.org/api/v2/versions/43267/files?per_page=100) and the [Zenodo behavioral archive](https://zenodo.org/records/5034463/files/cannonBehavData_forDryad.zip?download=1). The reported archive SHA-256 is `62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6`.

The manifest records these original retrieval commands, reproduced here for provenance only.

```sh
python3 research/adaptive-learning/experiments/br-001/sources.py --metadata-only
python3 research/adaptive-learning/experiments/br-001/sources.py --download
```

Assessment performed by Codex using local shell utilities and Python 3.11.9 standard-library arithmetic, JSON, XML and SHA-256 checks. No model fitting, dependency installation, paid inference or external account access was performed. No more specific model identifier or inference cost is available.

## Strongest warranted claim

**In these 39 participants, excluding updates immediately following oddballs increased the estimated context interaction by 0.0532 coefficient units, or 8.04% of the restored estimate. The paired 95% interval was [0.0323, 0.0741]. The change exceeded every observed matched random-deletion shift, while restoring all eligible updates preserved the opposite surprise effects across contexts.**

The evidence supports sensitivity of the estimated magnitude to selective exclusion. Practical importance at the exploratory 0.07 threshold remains inconclusive.

Report both masks and their paired uncertainty when presenting this estimate. Preserve the BR-001 numerical concern and distinguish the pending independent BR-002 verification from this completed scientific assessment.

The results do not establish selection bias relative to a known true effect, a memory mechanism, prospective predictive validity, an agent memory policy or replication beyond the original sample.
