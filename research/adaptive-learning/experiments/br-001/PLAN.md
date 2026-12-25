# BR-001 · Frozen behavioral reproduction plan

2026-12-25 UTC · Prepared in Codex Desktop after reading the publication, MATLAB sources and archive schema, before computing participant or group outcomes. The owner prospectively authorized this behavioral cycle through strategy in the replacement specification. The queue must still record approval after this plan is committed.

## Hypothesis and falsifier

Does context change how surprise modulates the effect of signed prediction error on the next shield movement? The primary hypothesis predicts a positive mean error × surprise × changepoint-context coefficient. A constant-rate response or a common surprise effect predicts zero contrast. A negative contrast contradicts the prediction. An interval spanning zero is inconclusive. A positive contrast can occur with both effects pointing the same way. Test the two signs separately against Figure 2 supplement 1. Alternatives include boundary artifacts, post-oddball selection, the retrospective event-rate estimate and differences in fitting conventions.

## Data and controls

Use only the behavioral ZIP from [Zenodo 5034463](https://zenodo.org/records/5034463), original [Dryad DOI](https://doi.org/10.5061/dryad.570pf8n), catalog version 43267, file 154749, 1,337,958 bytes, MD5 235fad11706c1b93c7a12b55fcde5757, SHA-256 62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6. Match the [article](https://elifesciences.org/articles/46975#fig2) and [code](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/tree/ed500ff28129c7d9a021fe167782bc07ebf7c23d) pinned in sources.py. Use Python 3.11.9, NumPy 1.26.4 and SciPy 1.14.0, CPU, deterministic, no random draws.

Include all 39 paired MATLAB records matched at intake to the Dryad filename roster. Ignore metadata and resource forks. No EEG, training, new sample, outcome-based trimming, train/test split or extrapolation. Order by cBal (1 oddball first, 2 changepoint first). Require 4 × 60 rows per condition, eight distinct contiguous runs per participant. Use main as changepoint. Compute in radians. Map outcome 360° to zero and use the argument of the complex quotient for signed outcome minus prediction and next minus current prediction. Never cross a block boundary. Drop terminal updates, nonfinite design/response and the update immediately following a labeled oddball within a block. Keep zero updates. Report counts sequentially. Use no bins or update/error ratios.

## Analysis

Follow main script lines 223–368, 2106–2140 and the two model helpers. Reconstruct the retrospective event hazard as the average of the two within-person NaN-omitting event flag means. This uses full-session latent labels only to recover the published scalar, plus the explicit post-oddball exclusion. It cannot be used for online prediction. Repeat the main model with fixed H = 0.14 as a prespecified sensitivity check, keeping the same selection. No future shield position enters predictors.

At block starts set relative uncertainty r = 0.99. With variance v = 1/sigma and current error e, surprise s is the uniform posterior with mass H/(2π) against (1−H) times the normal density at e with variance v/(1−r). For the next within-block trial use V = sv + (1−s)rv + s(1−s)[e(1−r)]² for changepoints. For oddballs use V = svr/(1−r) + (1−s)rv + s(1−s)(er)² + 1/driftConc(next). Then r(next) = V/(V+v).

Center context C (binary), r, s and hit within participant across all rows before exclusions. Use intercept, e, eC, er, es, esC, e·hit with centered moderators. For the supplement replace es and esC by es gated by each uncentered context indicator. Directly refit. Fit von Mises residuals with zero uniform mixture, bounds [0.0001,100] for concentration and [−5,5] for coefficients. Start at concentration 5, error slope 1, others 0. The MATLAB log-prior floor makes its width-5 prior constant. Use the equivalent likelihood with analytic gradients and bounded L-BFGS-B. Report optimizer failures and boundary hits. Independent code must read the original archive separately, reconstruct the design and refit the primary contrast without importing the executor. A profiled concentration or different optimizer is acceptable. Preserve discrepancies without tuning against the target.

Across 39 independent participant coefficients use two-sided one-sample t tests against zero (38 df), sample SD, SEM, 95% t intervals and exact numerical p values. One primary test at .05. Report remaining Figure 2F slopes and both supplementary slopes as descriptive reproductions with nominal intervals and p values. The fixed-hazard check is diagnostic. No multiplicity-adjusted discovery claims.

## Decision rule

Numerical reproduction requires primary t within 0.05 of 9.9, mean within 0.005 of 0.71 and SEM within 0.005 of 0.07, reflecting half of each printed unit. Apply the same precision rules separately to all printed secondary t, mean and SEM values. Compare p values descriptively because notation and rounding differ between caption and text. Directional agreement requires positive primary lower CI and the supplementary changepoint interval above zero and oddball interval below zero. Flag partial agreement when numeric targets fail despite matching directions. For independent verification require identical inclusion counts, absolute primary mean and SEM differences ≤ 0.00001 and t difference ≤ 0.001. These allow floating point and optimizer variation while remaining far below publication precision. Investigate larger gaps and report them unresolved if necessary. No changes to thresholds or selective refitting.

## Budget and stop

Local CPU only, up to 30 minutes per calculation, existing subscription only. Stop on changed hashes, unexpected cohort or block structure, failed convergence, nonfinite estimates or missing inputs. Keep unsuccessful attempts and document technical corrections before retry. No subsequent experiment. This reuses the original sample and tests a Python port, with no direct MATLAB runtime comparison. Aggregate figures replace participant-level displays for privacy. Save only reviewed, aggregate evidence publicly.
