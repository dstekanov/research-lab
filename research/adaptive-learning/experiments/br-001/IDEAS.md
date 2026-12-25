READY

## Candidate branches

Codex used a local shell to review the supplied reports, code and audit notes. These are proposals for separate approval. Neither test was run. Both use the original 39 participants for exploratory sensitivity analysis. The proposed thresholds are decision aids, independent of the frozen reproduction criteria. Novelty is limited to questions left open in this packet.

### 1. Does removing post-oddball updates materially change the contrast?

**Hypothesis.** Excluding corrective movements after oddballs inflates the changepoint minus oddball interaction by at least 0.07 coefficient units, roughly one tenth of the observed 0.715. The [audit](AUDIT.md) counted 1,319 exclusions in one condition, leaving 7,885 oddball and 9,204 changepoint updates. Alternatively, the same context effect persists during recovery and the rule mainly changes precision.

**Test.** Restore those 1,319 rows only. Keep block boundaries, centering, retrospective hazard, design and fitter fixed. For each participant subtract the restored interaction from the published-mask fit. Report the mean paired difference, its 95% t interval and both context slopes. Compare against 100 seeded placebo masks removing equal counts of randomly selected eligible oddball-condition updates within each participant and block.

**Decision.** An interval above +0.07 supports material inflation. An upper limit below +0.07 falsifies that prediction. An interval inside ±0.07 supports practical stability, while a shift below −0.07 indicates material attenuation. Report overlapping cases as uncertain. A similar placebo shift weakens the recovery explanation. Prioritize this check to decide whether reuse requires reporting both masks. It is a feasible preprocessing diagnostic using the verified ZIP and Python port. Budget one analyst hour and up to 30 local CPU minutes.

### 2. Does surprise mainly change whether people move?

**Hypothesis.** Context changes the probability of making any movement, accounting for at least half the interaction. The [independent notes](INDEPENDENT.md) count 5,274 unchanged predictions among 17,089 retained transitions. Alternatively, people move equally often across comparable trials but change the size or direction of their movements.

**Test.** Keep the original mask. Within participant, model movement by logistic regression using context, absolute error, surprise, uncertainty, hit and the surprise by context interaction. Define movement from unequal stored predictions modulo 360°, avoiding floating-point angle noise. Fit signed circular updates among movers with the original design. On the same rows combine predicted movement probabilities with conditional mean sine updates, assigning zero to stays. Regress these expected responses on the original design twice, first with fitted probabilities and then with each participant’s constant movement rate. Compare the interaction coefficients using paired participant resampling.

**Decision.** For a positive full interaction A and constant-rate interaction B, an interval for B − A/2 wholly below zero supports the prediction, wholly above zero falsifies it. Use 95% intervals. Treat poor overlap, unstable fits or uncertain signs of A as inconclusive. This descriptive decomposition uses a different response scale and cannot identify a causal mechanism. It could justify modeling movement initiation separately. Feasible with the same ZIP and Python stack, subject to enough movers and stays per context. Budget half an analyst day and 30 local CPU minutes.

## What to stop

Keep the [referee’s concern](REFEREE.md) open. Neither branch explains the discrepancy between t = 9.98459 and 9.9. Stop tuning fits or rounding rules to close it. Revisit numerical fidelity when original estimates or comparable MATLAB output become available. Reserve independent data for confirmation. Neither proposal warrants an online prediction claim or a persistent-memory policy.

## Prior-work qualification

The [original methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC6716947/) already say including post-oddball trials leaves the principal findings intact. The additional value of the first proposal is a quantified within-person change and a matched random-exclusion control. The [MATLAB script](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/blob/ed500ff28129c7d9a021fe167782bc07ebf7c23d/nassarBrucknerFrank2019_analysis.m#L298-L307) already contains a binary update model. The second proposal adds a decomposition with an explicit movement definition. No priority claim is made for either idea.
