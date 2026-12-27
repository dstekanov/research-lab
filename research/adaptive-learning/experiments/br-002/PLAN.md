READY

# BR-002 · Frozen post-oddball sensitivity plan

2026-12-27 UTC · Exploratory child of [BR-001](../br-001/STRATEGY.md). The owner authorized this scope through strategy and reviewed technical publication. Record approval after this freeze, before computation. Pin the controller and parent at [e6132d8](https://github.com/dstekanov/research-lab/commit/e6132d861f8edda2027891296955a372c2cb8c96).

## Hypothesis and falsifier

Does excluding updates to the observation immediately after an oddball inflate the interaction between surprise and context by at least 0.07 coefficient units? A smaller shift could preserve the original direction, or the opposite effect could occur. A paired interval with upper endpoint below +0.07 contradicts material inflation. Compare with equal-count random deletion to distinguish selective removal from sample size effects. Neither outcome identifies a cognitive mechanism or explains the BR-001 numerical discrepancy.

## Data and controls

Use the [BR-001 inputs, definitions and equations](../br-001/PLAN.md) and [source pins](../br-001/ARTIFACTS.md). Verify the behavioral ZIP SHA-256 `62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6`, bytes, MD5 and CRCs. Use Python 3.11.9, NumPy 1.26.4 and SciPy 1.14.0. Reuse all 39 paired participants once each, with no train/test split, EEG, trimming or new subjects. Pair within each MATLAB file and order participants by lexicographically sorted archive member path, checking unique numeric IDs. Hash the UTF-8 concatenation of those member paths each followed by LF (no header).

Preserve the eight 60-trial blocks per participant, cBal ordering and radian complex-quotient angles. Compute predictors once on all 480 rows, including the retrospective mean of within-context event rates, surprise, relative uncertainty, hit and within-person centering. No deletion changes a history. Exclude block terminals and invalid rows throughout. Keep zero updates. Use the original seven-column primary model including error × surprise × centered changepoint context. Also directly fit both surprise slopes via the parent separate design. Apply the same von Mises likelihood, zero mixture, concentration bounds 0.0001 to 100, coefficient bounds ±5, start at concentration 5 and error slope 1 with other slopes and intercept zero. Use parent L-BFGS-B settings and gradients unchanged throughout.

- **A** uses the original mask. Require 18,720 rows, 312 terminals, zero other nonfinite rows, then 1,319 within-block post-oddball deletions, retaining 7,885 oddball and 9,204 changepoint updates. Verify BR-001 primary mean, SEM and t against its saved JSON before fitting B or C.
- **B** restores exactly those 1,319 rows, giving 18,408 updates.
- **C** starts from B for each of 100 masks indexed m = 0…99. For each m create one NumPy Generator(PCG64(20261227 + m)). Iterate participants as above and their four oddball blocks in task order. In each such block take k = number of B rows deleted by A in that block. Draw positions via rng.choice(59, size=k, replace=False) from zero-based within-block positions 0…58, even for k = 0. Remove only those positions, allowing overlap with the original exclusions. No other RNG calls. Hash all C deletion indicators together with SHA-256 in mask, participant, oddball block, position order, one unsigned byte per position 0…58 (1 removed, 0 retained), no separators. Require exact within-block counts and unchanged changepoint masks.

## Analysis

Primary estimand is the equally weighted mean of Δᵢ = interaction Aᵢ − interaction Bᵢ. Report median, sample SD, SEM = SD/√39, 95% two-sided t interval, paired t test against zero (38 df, two-sided α = .05), dz = mean/SD, 100 × mean Δ divided by mean B (undefined at zero), counts of positive, zero and negative Δ and sign agreement of A and B. Expected half-width is approximately 0.324 paired SD. Report range of leave-one-participant-out means and largest absolute change. Use the same participant-level inference per arm for interactions and both condition slopes. Summarize circular residual dispersion as mean 1 − cos(residual) over retained rows and separately on restored versus other oddball rows under B. Count successful fits and bound hits within 0.000001 by model.

For each mask compute the mean paired C − B over the same people. Report the reference mean, SD, 2.5%, 50% and 97.5% linear quantiles, Monte Carlo SE of its mean and fraction at least as extreme in absolute magnitude as the observed mean Δ, including ties, with a 95% exact binomial interval for this simulation fraction. Interpret conditionally as a descriptive diagnostic. Masks are not participants. Only Δ is primary. Other tests and intervals are descriptive without multiplicity claims.

## Decision rule

Apply the paired 95% interval strictly. Entirely above +0.07 indicates material inflation, entirely below −0.07 material attenuation, entirely inside (−0.07, +0.07) practical stability, and all other cases inconclusive. The margin was suggested **after seeing BR-001** in [IDEAS.md](../br-001/IDEAS.md). It has no independent validation. No formal equivalence test. Statistical significance alone does not determine practical importance. If stable, retire the exclusion question for this estimate. Otherwise report both masks and uncertainty.

## Budget and stop

Local CPU only, 30 CPU minutes per implementation. Halt on wrong pins, structure, counts, nonconvergence, nonfinite estimates, failed baseline or incomplete control set. Preserve the attempt, document technical correction and obtain a recorded retry before rerunning. Never change endpoints, seeds, tolerances or fitting rules to resolve a miss. Independently rebuild from the archive using the BR-001 audit approach in a separate blind context. Freeze that output before comparison. Require exact pairing and mask digests and counts. For baseline and independent checks require absolute differences ≤ 0.00001 in primary means and SEMs and ≤ 0.001 in t (A, B, paired Δ where applicable). Check C − B group means within 0.00001 per mask. Investigate larger discrepancies and keep unresolved concerns visible. Only aggregate outputs may be public.
