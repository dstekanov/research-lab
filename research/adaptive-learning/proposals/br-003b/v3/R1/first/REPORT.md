# Independent statistical review before launch

**Recommendation — hold execution.** The family-level tests are conservative under independent sampling and a stable service. The central, complete-data planning case needs about 1,408 families for both an 80% positive screen and an 80% useful-gain exclusion screen on the regular grid. At 90%, use 1,920. These are conditional calculations, with no evidence yet for the effect size, variability, failure rate or tariffs. A $500 ceiling buys only 492 core families at the cheaper full request cap. A reliable plan needs a defensible cost ceiling, a ruling on missing forecasts and evidence for the precision assumptions. Only the owner can choose the utility margins and authorize scope.

## Evidence boundary

I read TASK, assumptions, statistics, rules, law, observations, prompts, both interface files and their diff, diagnostics and rubric. All 12 files matched the supplied SHA256SUMS whose SHA-256 is `e9ca308d62a3a568716adb62124613c9f4d30b42409e4d30f3f2696e7d8ff950`. This review uses only that packet. All numerical studies below are synthetic family contrasts or analytic design checks. No service, actual behavior, task stream, evaluation seed, pilot or external results entered the analysis.

## Estimand and design

Let D−C mean squared-error loss in D less that in C on the same case, scored before reveal. For each family average D−C equally over I and P at row 19 and over the fixed repeats to obtain X. Average X across all assigned families. Use the reverse sign C−D for the three protected coordinates I at 19, S at 19/21/23/25 and P on B at 20/22/24/26, averaging within family. One decoding repeat is planned. Repeats, observations, paths and interventions are dependent. The experiment estimates the effect of offering this interface, including wording, for this service and law. Use is a downstream variable. Keep every nonuser.

* The same I/P history through decision 18 forces a single forecast there. Separate calls earlier than 19 for I and P create an artificial contrast. S separates at 18. Audit one inherited snapshot per group, copied only after reveal, identical raw rows across arms, D reset, random service order and full request positions. C/D differ by the lifetime word in the packet. Equality of token positions and absence of hidden persistence need independent implementation checks.
* Independent family tapes and service draws are mathematical assumptions. Literal rejection of duplicate finite tapes induces sampling without replacement. Define duplication at the level of an independent continuous tape or audit ID, or justify the approximation and tail calibration. Shared service shocks, model changes, clustered templates or reuse of state require stopping or redesign at the highest shared unit.
* The affected P contrast equals 2X + I and must fall in [−1,1]. I imposes only an upper bound. For example, mean X=.02 and I=−.08 imply P=−.04, so aggregate success can coexist with worse performance after persistent change. The severe gate omits the affected P outcome. Present both path components. Require a separate prespecified P safeguard if the owner needs a persistent-path guarantee.
* The most plausible overclaim is attributing a gain to explicit competing accounts or retrieval. Row 18 alone predicts row 19 with marginal agreement (r²+(1−r)²) averaged over r, or .7125. That follows from independent errors under the same current majority for these two rows on both paths. A recency cue can help without that mechanism. One successful read anywhere on an eligible route is weak evidence of exposure. Key names and listing results can also convey state. Predefine earlier-value version ancestry and report retrieval opportunities, other channels, and rates separately. A randomized clone contrast can test availability. A/B change information or strategy. Keep A/B, whole-store and key interventions and forced playback outside the primary comparison.
* H6's difference of two C−D contrasts has range [−2,2]. Rescale both observations and equivalence margin if applying the bounded test. The absolute P-on-B guard alone cannot establish H6. H4 through H6 remain descriptive. The diagnostics link to DECISION-RULES.md has only rules.md as a counterpart in this packet.

## Inference and falsifiers

For a proposed lower threshold m in (−1,1), the factor equals .05+.95(1+x)/(1+m). Its expectation under mean ≤m is at most one. Independence gives the same bound for the product. The product decreases in m and increases in every observation. Markov therefore limits false lower crossings of 40 to .025. Reflect x and m for the upper test. Invert monotonically by bisection with boundary retention. A tie fails the strict test. Two tails give at least .95 coverage per coordinate. Fixed bets can retain positive width as N grows because the expected log factor at the true mean is negative for nonconstant data.

At N=1,408, synthetic exactly balanced signs give intervals [.02255,.03757] for benefit .03±.10 and [−.00579,.00579] for a guard 0±.08. Even a constant zero guard needs 387 families for its upper limit to clear .01. The severe event is a family OR over protected comparisons and repeats, with C wrong-class mass ≥.95 and D ≤.50. Invert binomial tails exactly. With zero events, U=1−.025^(1/N) first falls below .02 at N=183. At N=1,408 at most 17 events pass and at least 43 establish harm.

Advance only with a valid complete design, benefit lower limit >.01, every guard upper limit <.01, severe upper limit <.02 and verified prior-value retrieval. For any false population component the conjunction lies inside that component's rejection event, bounding false advance by .025. No mutual independence of endpoints is needed. The individual intervals do not give joint 95% coverage. Exclude useful gain when the benefit upper limit is below .01, even with no retrieval. This concerns deployment and says nothing about incapacity. For stand-alone harm, use lower products >160 for each guard or a .00625 exact lower tail for severe risk above .02. The union bound is .025. Retain overlapping harm and exclusion. Otherwise report inconclusive. Wrong law, leakage, cap violation, truncation, drift or audit failure invalidate the run. No early favorable stopping.

## Synthetic planning calculations

The first implementation enumerates 16 joint sign vectors. Each benefit sign has probability 1/2 and each guard agrees conditionally with probability (1+ρ)/2, giving guard correlation ρ². The rare stable coordinate instead takes .8 independently with probability .0125. Only stable shifts at the guard edge and unsafe alternative. In the nonuse and silent scenarios the assigned mean benefit is .01 and zero respectively. Draw missing counts, multinomial complete-vector counts, severe counts and verified-use counts on the observed families, in that order. PCG64 uses SeedSequence [20261227, zero-based scenario index, N], with 20,000 studies per cell. Thresholds are evaluated directly by log products and exact binomial CDFs. Endpoint examples use separate inversion.

The regular grid combines the six base counts with 128-family increments from 384 through 4,096 and 512-family increments through 8,192. The union adds the counts affordable at all four supplied budgets across both plans, prices and usage cases, assuming unbilled pre-dispatch retries. Tables give the first cell where the estimated decision probability minus two estimated Monte Carlo standard errors meets the target. Parentheses give the preceding tested count on that same grid.

| Synthetic decision | Regular 80% | Regular 90% | Union 80% | Union 90% |
|---|---:|---:|---:|---:|
| Low variation, advance | 768 (640) | 768 (640) | 680 (661) | 768 (680) |
| Central, advance | 1,152 (1,024) | 1,408 (1,280) | 1,152 (1,024) | 1,322 (1,280) |
| High variation, advance | 5,632 (5,120) | 7,168 (6,656) | 5,458 (5,120) | 7,168 (6,656) |
| Zero mean benefit, exclude | 1,408 (1,280) | 1,920 (1,792) | 1,322 (1,280) | 1,920 (1,800) |

The second implementation samples the count of positive benefit signs, then three independent conditional sums of binomials and exact beta-quantile event gates using development seed 27122026. I also summed probabilities over benefit counts and conditional guard counts, cubing the conditional single-guard pass probability and applying the independent event and read gates. Summation windows omit at most 8 exp(−72) by Hoeffding, before floating-point error. The null exclusion check needs one binomial CDF. The two simulation sets agree with these calculations within 2.70 individual standard errors across 27 selected points.

| N | Central advance by summation | Null exclusion by summation |
|---:|---:|---:|
| 492 | .0768 | .2789 |
| 832 | .5404 | .5688 |
| 1,152 | .8380 | .7319 |
| 1,322 | .9078 | .8031 |
| 1,408 | .9346 | .8245 |
| 1,920 | .9902 | .9248 |

The 1,322 null screen is fragile. Its first simulated probability .8067 clears the adjusted screen at .8011. The second estimate .8038 misses after adjustment, and the summed probability minus two simulation standard errors is .7974. At 1,792 the second seed clears 90% after adjustment but the first misses. Discrete count cuts can reduce power when N increases slightly. These grid screens carry no simultaneous guarantee. Fix the resource grid and interpretation before budgeting. The maximum pointwise simulation standard error is .00354.

For comparison a single normal coordinate needs ceil[((z(.975)+z(power))σ/gap)²] families. At 80% and 90%, respectively, central benefit alone needs 197 and 263, one central guard 503 and 673, and null exclusion 785 and 1,051. Inverting a noncentral t upper tail at t(.975,N−1) with noncentrality √N gap/σ gives 199/265, 505/675 and 787/1,053. These marginal parametric benchmarks omit the bounded tests and conjunction.

### Checks that could overturn a favorable reading

* Across 1,965 synthetic cells the lowest estimated marginal coverage of a mean was .98855. Estimated severe coverage reached .94655 at N=10,917, risk .005. Direct summation gives .951295. The largest simulated tail-edge advance was .02530 at N=5,632, with exact event-pass probability .024896 bounding the conjunction. Simulated severe harm reached .007 at the edge at N=680, with exact tail probability .006208. Selection across many noisy cells matters. These pointwise discrepancies are consistent with simulation noise.
* Benefit-edge, stable-edge and rare-skew maximum simulated advance rates were .00370, .00405 and .00410. At 1,024 the positive-correlation case advanced .73845 versus .74365 centrally, nonuse .00265, silent zero, unsafe zero with harm .99685, flat 1 and tiny .99355. An observed Monte Carlo zero does not prove zero risk. Silent cannot advance by definition.
* The support check |2X+I|≤1 passes for all enumerated cases. Some cases are purely algebraic stress tests. At one repeat, flat implies constant affected P gain .06. For two valid pre-reveal probabilities, a nonzero squared-loss contrast changes sign between possible outcomes. Both outcomes have positive probability. A deterministic .06 gain is therefore infeasible for those forecasts. The severe indicator also depends on the same predictions as the guards. Independent flag draws and two-point signs are planning devices. They supply no empirical variance evidence.

## Missingness can dominate precision

Score the first invalid forecast at loss 1. Do not replace it. For any affected family retain its denominator and put each unknown coordinate at −1 for lower evidence, +1 for upper evidence, severe at 1 for safety and 0 for harm, with no unverified read. The separate worst cases need not be jointly attainable. This gives a conservative directional screen. Require the conclusion to survive the operational and envelope analyses. Clarify in advance which malformed, refused, timed-out or absent responses trigger the whole-family envelope, how the operational severe flag is represented when a probability is unavailable, and which failures invalidate the design. The Boolean severe field alone cannot encode unknown status without an explicit missing mask.

Each fully adverse missing family contributes log(.05)=−2.99573. If the complete-case expected log factor is G and the independent missing fraction is f, growth falls to (1−f)G+f log(.05). The break-even fractions are .00477 for central benefit, .002215 for a central guard, .001001 for a high-variation guard and .001670 for null exclusion. Above the latter threshold the robust null test has negative expected growth, so merely increasing sample size fails asymptotically under this planning law.

The following sums condition on binomial missing counts, omitting less than 10⁻¹² missing-count mass per cell. Only the .002 central case is supplied as a missing scenario. The other rates and null sensitivity are supplemental stress checks. Missingness dependent on losses could change these probabilities.

| Family fraction missing | Central advance at 1,408 | Null exclusion at 1,408 | Central advance at 1,920 | Null exclusion at 1,920 |
|---:|---:|---:|---:|---:|
| 0 | .935 | .825 | .990 | .925 |
| .0001 | .886 | .785 | .970 | .890 |
| .0005 | .686 | .627 | .825 | .732 |
| .001 | .466 | .452 | .589 | .527 |
| .002 | .187 | .210 | .225 | .224 |

At .002 even N=8,192 gives .401 advance and .216 exclusion. Neither reaches 80% on that grid. There are 20 distinct required arm-forecast slots per family for one repeat. With independent slot failures, .002 per family corresponds to about .0001001 per slot. A 32-family feasibility exercise with no failures could not substantiate reliability at this scale. Its exact two-sided 95% upper endpoint for a family failure rate is .1089. Duplicated decoding within families cannot turn 32 independent units into 64.

## Resources and open decisions

There are 17 shared nodes, two at 18 and 24 at 19–26, giving 43 decisions and 686 past rows per arm. Core uses 86 decisions and 1,372 past rows. Expanded uses four arms plus eight removal-clone slots and eight playback slots, giving 188 and 3,032. I charge 80 additional tokens per A/B call and 512 per playback call, including resends. With mean tool turns u mixed over adjacent integers, requests per decision are 1+u and expected accumulated preceding exchanges are u+max(0,u−1). Apply these multipliers to complete prompts and exchange overhead respectively. At cap each of three complete inputs already includes all overhead.

I used the supplied illustrative tariffs, no cache savings, 20% reserve outside cap, and technical retry fraction per decision. A documented pre-dispatch rejection consumes an attempt and time with zero billed inference in the main budget. At cap allow four attempts and three billed calls per decision. If billing or retry semantics differ, the alternatives in rates, combined and padded show the extra exposure. Padding billable call volumes by 1+r changes the central 90% and null 80% union selections to 1,361. No tariff, rate limit, or provider behavior was verified.

| Scenario | USD per family | Families for $25 / $100 / $250 / $500 | USD at 1,408 | USD at 1,920 |
|---|---:|---:|---:|---:|
| Core mini base | .120082 | 208 / 832 / 2,081 / 4,163 | 169.07 | 230.56 |
| Core large base | .400272 | 62 / 249 / 624 / 1,249 | 563.58 | 768.52 |
| Expanded mini base | .277675 | 90 / 360 / 900 / 1,800 | 390.97 | 533.14 |
| Expanded large base | .925584 | 27 / 108 / 270 / 540 | 1,303.22 | 1,777.12 |
| Core mini cap | 1.015488 | 24 / 98 / 246 / 492 | 1,429.81 | 1,949.74 |
| Expanded mini cap | 2.219904 | 11 / 45 / 112 / 225 | 3,125.62 | 4,262.22 |

Base core mini uses 129 billed calls, 102,464 input and 5,160 output tokens per family. A separate hypothetical 32×2 pilot costs $7.69 base core mini or $17.77 expanded mini. At 1,408 families base core needs roughly 6.39 hours and expanded 13.97, using the maximum of 16-family waves, 4,500 attempts/min and 900,000 total tokens/min. At core cap the corresponding estimate is 252.27 hours. These estimates omit provider delays and independent human review. A budget stop invalidates the incomplete experiment. A favorable expected cost does not guarantee completion.

Resolve the scientific value of the margins, relevance of persistent-path harm, allowed missingness, design-versus-budget grid, family generation independence, treatment of retry costs, resource ceiling and provider qualification before any launch decision. Preflight maximum legal exchanges, tool-output quoting and replay exposures. Freeze endpoint precision around strict thresholds and the operational invalidity table. Require evidence that the chosen configuration can complete the authorized design. Evidence of excessive failures, residual state, hidden changes, an infeasible cost bound or inadequate null precision would reverse a favorable feasibility judgment.

## Audit trail

For regeneration use a fresh copy of this input packet with only the output Python sources present. CSV outputs use exclusive creation. From the packet root, with Python 3.11.9, NumPy 1.26.4 and SciPy 1.14.0, run these commands in order.

```
shasum -a 256 -c SHA256SUMS
python3.11 -B output/check.py
python3.11 -B output/verify.py
python3.11 -B output/sensitivity.py
python3.11 -B output/supplemental.py
python3.11 -B output/replay.py
python3.11 -B output/edges.py
```

The primary 541 cells and prices replayed identically after isolating the driver for reuse. Supplemental cells complete the cross of 15 scenarios and 131 distinct counts including the retry sensitivity. A selected count can belong to several grids. No cells failed or timed out. Reported calculation CPU times were 14.84, .95, 13.42, 40.11 and 15.37 seconds for the first five scripts. The final three-point binomial audit took under one second wall time. Each calculation completed within the 420 second limit.

* synthetic and supplemental contain pointwise event probabilities, coverage and MC screens. screens and padded show sample selection under each convention.
* verification, intervals, severe, edges and benchmarks provide independent checks. missing gives the supplemental conditional sums.
* rates, costs and combined report resource assumptions, pilot and separate main-study costs, plus combined spending and sensitivity to alternative retry accounting.

All artifacts were frozen locally before any external comparison. The UTC record and SHA-256 manifest accompany this report.
