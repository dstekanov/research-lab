# BR-002 independent blind recalculation

The owner authorized this exploratory behavioral reanalysis after freeze f95af519c7b2c45ddd264bcacf9242ef60a40c0d. I used the supplied plan copy (SHA-256 2bb3f4470e681b3958daed38718e0827e6a77cde276210e1f6d0814597c34588), parent materials and original ZIP only. No BR-002 executor code or estimates were consulted.

## Recalculation

The standalone program accepts two positional arguments, the archive and output JSON. It embeds only the three baseline targets from the parent results file (SHA-256 33b1479addead8fe1159203b32d4c2c79996c35528936f2bcbb4ee6ffdbe0f38). It checks Python 3.11.9, NumPy 1.26.4, SciPy 1.14.0, archive size, MD5, SHA-256 and CRCs. Each file supplies one matched pair. Numeric IDs must be unique. The pairing digest covers sorted UTF-8 paths with one LF each.

The parent audit computes complex-quotient angles within blocks, mapping outcome 360° to zero. It averages the two context event rates per person and tracks uncertainty through (1 − r)/r, resetting r to 0.99 each block. Context, uncertainty, surprise and hit are centered across all 480 rows in counterbalanced order. Both designs are fixed before any selection. A excludes the next within-block update after an oddball. B restores it. Both keep zero movements.

I retained the independent parent SLSQP method per the review instructions. With zero mixture and positive concentration, minimizing the sum of 2 sin²(residual/2) gives the coefficient optimum for every concentration. The analytic gradient uses the sine of fitted minus observed angles. SLSQP starts at unit error slope and zero elsewhere with bounds ±5, ftol 1e−12 and 500 iterations maximum. The scaled Bessel ratio score gives concentration by a bracketed root or a boundary at 0.0001 or 100. Profiling removes the need for a concentration start. This differs from the executor specification of joint L-BFGS-B starting at concentration 5. Both designs are optimized directly. The separate design gates centered surprise times error by oddball and changepoint indicators.

## Method checks

Each control starts from B with a fresh PCG64 generator seeded at 20261227 plus the zero-based mask index. Sampling without replacement includes calls for zero deletions. The digest streams one byte per possible oddball update in mask, sorted participant, task block and position order. The program checks block totals and unchanged changepoint masks. Control summaries follow seed order. Dispersion averages 1 − cos(residual) over rows. B subsets use the primary fit. Bound counts use 1e−6 proximity.

All input checks passed. The 39 pairs contributed 18,720 rows, 312 terminals and zero additional nonfinite exclusions. A removed 1,319 updates and retained 7,885 oddball plus 9,204 changepoint updates. B retained 9,204 per context. Before B or C fitting, absolute A deviations from BR-001 were 2.28e−10 or less for mean, 7.44e−10 or less for SEM and 1.07e−7 or less for t. All 7,956 fits converged in one run using about 12.2 CPU seconds. Per design, concentration reached 100 twice in A, twice in B and 200 times across C. No coefficient reached a bound.

The frozen JSON includes both digests. Comparison remains pending. Require identical counts and digests, absolute mean and SEM differences ≤ 0.00001 and t differences ≤ 0.001 for A, B and paired estimates, and absolute differences ≤ 0.00001 for each corresponding control mean.

## Consequences

Participant means receive equal weight. The primary two-sided paired test uses sample SD, SEM and a t interval with 38 df. A averaged 0.714766 and B averaged 0.661562. A − B averaged 0.053204 (95% CI 0.032308 to 0.074101), t = 5.15432, p = 0.00000819. The difference was 8.04% of mean B, with dz = 0.82535 and median 0.04299. There were 31 increases, eight decreases and no ties. All interaction signs agreed across masks. Leave-one-out means ranged from 0.04761 to 0.05710 with maximum absolute change 0.00559.

Under B, restored oddball rows had higher dispersion (0.08617) than other oddball rows (0.04923). The 100 matched random deletions gave mean C − B of 0.000391, sample SD 0.007598 and Monte Carlo SE 0.000760. Linear 2.5%, 50% and 97.5% quantiles were −0.013165, 0.000492 and 0.015396. None equaled or exceeded the observed absolute shift (exact 95% binomial interval 0 to 0.03622). This diagnostic is conditional on the sample and deletion scheme. Secondary results are descriptive without multiplicity claims.

The paired interval excludes zero and crosses +0.07. Practical importance remains inconclusive under the frozen rule. Report both masks. The margin was chosen after BR-001 and lacks independent validation. This analysis establishes neither equivalence nor a mechanism and does not resolve the parent numerical discrepancy.
