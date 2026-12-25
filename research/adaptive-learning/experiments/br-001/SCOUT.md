# BR-001 · How context changes the response to surprise

**Attempt 0001 blocked. Attempt 0003 ready for planning.** This is a review of the published analysis, prepared with Codex Desktop. No participant outcomes have been computed. [Access record and source pins](ARTIFACTS.md)

## Which result would answer the question?

In the changepoint condition an unusual observation may signal a new aim. In the oddball condition it can be unrelated to an aim that continues to drift. A fixed response to prediction error would miss this distinction.

[Nassar, Bruckner and Frank (2019), Figure 2](https://elifesciences.org/articles/46975#fig2) separate the prediction in C, an individual's observations in D, the design in E and the group evidence in F. The target is the orange coefficient in F, the interaction of signed prediction error, model surprise and condition. The caption reports **t(38) = 9.9, p = 4 × 10⁻¹²**. It also reports **t(38) = 0.8, p = 0.43** for pooled surprise. Both numbers are published reference values. A contrast between effects does not by itself establish opposite signs or equivalence to zero for the pooled effect.

## Trace from observations to test

Line references refer to the [pinned main MATLAB script](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/blob/ed500ff28129c7d9a021fe167782bc07ebf7c23d/nassarBrucknerFrank2019_analysis.m).

| Step | Evidence and implication |
|---|---|
| Cohort | The paper's Participants and Task sections describe 39 people and four experimental blocks of 60 trials per condition. Lines 112–121 and 165–223 discover participants from filenames and order conditions using cBal. Reconcile the archive with public file metadata before accepting the sample. Do not use neural observations. |
| Geometry | Lines 226–263 convert degrees to radians and compute signed circular outcome minus prediction and next prediction minus current prediction. CircStat uses the angle of the quotient of unit complex numbers. Check antipodal ties. Drop the last update in every block. Never bridge conditions. |
| Model | Lines 266–282 initialize relative uncertainty at 0.99 per block and use reciprocal noise concentration as variance. Only the oddball condition adds drift variance. The helper uses current error and recursively updated uncertainty to compare a Gaussian against a uniform event component. |
| Design | Lines 288–295 use an intercept, signed error and error multiplied by each of centered condition, relative uncertainty, surprise, surprise × condition and hit. Center before selection. Column six is the primary coefficient. No error bins or averages of update/error ratios enter the test. |
| Selection | Lines 317–334 discard updates on trials immediately after oddballs within block and require finite updates and design. Keep zero updates. The separate binary model is outside the target. |
| Fit | Lines 325–346 and the circular fitter use von Mises residuals, zero uniform mixing, concentration in [0.0001, 100] and seven coefficients in [−5, 5]. Initial concentration is 5, the error slope starts at 1 and other coefficients at 0. |
| Group | Lines 2106–2125 use one-sample t tests on participant coefficients. An intercept screen used for plotting is vacuous under the fitted bounds. Lines 2125–2140 use scaled values only for horizontal jitter. Plotted heights are raw coefficients. |

## Issues identified before fitting

* The [article's behavioral methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC6716947/) describe ±1 condition coding. The script centers a binary changepoint indicator, yielding ±0.5 for a balanced sample. The scale of the interaction coefficient changes. Do not compare raw coefficients across encodings without conversion.
* The article describes weak Gaussian priors. In [the fitter](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/blob/ed500ff28129c7d9a021fe167782bc07ebf7c23d/helperFunctions/fittingCircularModels/fitLinearModWCircErrs.m#L70-L83), a sum of log densities at width 5 is always negative. A positive floor makes that contribution constant. An active prior would change the objective.
* Line 239 uses the full sequence of latent event indicators to estimate hazard. The topic excludes future observations and latent labels from predictors. A fixed task hazard of 0.14 avoids that dependency but changes the implementation. Specify the permitted comparison explicitly before fitting. Filtering after oddballs is a distinct sample-selection operation.
* Validate actual block labels, missing fields, subject coverage and file structure before freezing any inclusion rules. Record a primary test, tolerances for published rounding and numerical agreement, participant-level uncertainty, independent implementation and failure policy. Keep any methodological variants separate.

## Research relevance and search limits

This is a computational reproduction on the authors' sample. Agreement would support reuse of the measurement code. Disagreement would first call for investigating the measurement chain. Neither finding would establish how an AI system should persist memory.

A targeted search on 2026-12-25 used the article DOI, archive name, study title, changepoint and oddball learning, agent-memory identifiers and ACM artifact criteria. [STALE](https://arxiv.org/abs/2605.06527) studies implicit memory conflicts. [Task-Specific Agent Memory for Continual Learning](https://arxiv.org/abs/2609.29144) examines cross-task interference. The latter title differs from the supplied search lead. These abstracts provide adjacent questions only. [ACM artifact criteria](https://www.acm.org/publications/policies/artifact-review-and-badging-current) motivate distinguishing runnable artifacts from independent results verification. The search was limited and warrants no novelty claim.

## Successful retry · 2026-12-25 UTC

Zenodo record 5034463 supplies the same DOI and archive MD5 as Dryad. File inspection found exactly 39 behavioral MATLAB records matching the 39 distinct numeric filename prefixes in the Dryad catalog, ignoring leading zeros. Each contains both required structures with 240 rows per condition and four blocks of 60. Both counterbalancing orders occur. The supplementary Figure 2—figure supplement 1 directly fits two context-specific terms, providing the evidence needed to assess both signs. The plan will distinguish retrospective reconstruction from a fixed-hazard sensitivity analysis. No outcome statistics were inspected during intake.
