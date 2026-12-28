# Decision review · BR-003B and the QA alternative

**Recommendation for the owner on 2026-12-28.** Preserve BR-003B v3 as an untested comparison for engineering utility. Pause redesign and expensive inference. First check whether a small, paired QA design can distinguish selective correction from generic caution. Do not create a benchmark suite until those checks pass. No new branch decision, pilot or change to the registry is implied.

[Scope and private input hashes](SCOPE.md) · [Calculations](check.py) · [Output](check.txt) · [Five-paper check](sources.md) · [Earlier H5c review](../h5c-prior-art/README.md) · [Proposed QA comparison](qa.md)

## What was independently checked

This is an AI-assisted, unblinded review of two supplied summaries. The owner-provided v3 links resolve to a different machine. Public main was 3694bc1. The GitHub commit lookup returned 422 for 7ee666a. That leaves the local scripts, full design, 362 simulation scenarios, actual interval inversion, 92-work ledger, reviewer isolation and tests unaudited. The technical release scanner concern remains unresolved. The available records suffice for a decision about what the summary can support. They do not certify the run.

### R1 · Planning and precision

- The five normal widths agree to rounding. The differences between v2 and R1 simulation estimates are at most 1.56 Monte Carlo standard errors assuming two independent runs of 20,000 draws per row. This compatibility check cannot validate the probability model or the reported fixed-bet intervals.
- For 1,920 independent families and loss probability 0.002 per family, 3.84 losses are expected and only 2.14% of runs lose none. Weighting only the first five conditional rates in the summary yields about 22.51% positive. If success beyond four losses is at most 1.47%, the approximate mixture lies between 22.51% and 23.01%. The simulated 22.34% is slightly below that range but differs from its lower edge by less than one Monte Carlo standard error. This conditional calculation concerns the supplied v2 scenario. It cannot be transferred to v3 partial outcomes.
- Even zero errors among 32 independent families leave an exact one-sided 95% upper bound of 8.94%. At least 149 independent families with zero events are needed to put this particular upper bound below 2%. Repeats from the same family are not new families. A feasibility pilot can measure costs and gross problems.
- [Standard token prices](https://developers.openai.com/api/docs/models/gpt-5.4-mini) of USD 0.75 and 4.50 per million, applied to rounded input and output counts, give roughly USD 6.55, 196.00 and 453.17. Differences are consistent with rounding of counts and total prices. The two budget capacity columns follow from the quoted per-family costs. The unrounded token counts and worst-case execution path were not available. No expenditure was authorized.
- The v3 scenario rates 85.91%, 47.12% and 0.98% describe a joint decision under different behavior assumptions. Request pass rates for each gate, probabilities of failing each gate alone, joint failures, true margins and Monte Carlo uncertainty. The summary does not isolate which gate binds. A setting violating a safety margin should seldom pass, even with high power for mean improvement.

### R2 · What would a win mean?

In v2, an isolated gain of 0.235 and persistent loss of 0.04 average to a gain of 0.0975. The added persistent gate addresses this failure mode. The constructed values only recover the reported average, without reproducing the reviewer's trajectories.

A second example applies to the meaning of a v3 win. Assume D fluctuates randomly between 0.35 and 0.65 with equal probability independent of the outcome. C reads an invariant reminder to forecast 0.5 and always does so. For either binary outcome the expected Brier advantage is 0.0225. Both branches improve, yet neither system interprets diagnostic evidence. This is an analytical counterexample to a mechanism claim from the mean and P gates. It is not a simulation of the full joint rule or evidence that any particular agent behaves this way. A gain from reduced variance is legitimate if H1 concerns utility. Test evidence sensitivity and transfer separately.

### R3 · Compression and limits

The supplied table implies a 0.027334 Brier gap relative to a calibrated last observation. A one-bit addition recovers 95.06% of that gap, and an imbalance counter recovers 98.25%. The denominator is a risk difference. These are not fractions of information in the Shannon sense or effects of enabling notes. Neither the generator nor the exact bit definition is present. The risks themselves cannot be independently derived from the summaries.

If 0.177510 is the optimal expected loss with all available evidence and no leakage, a gain of 0.03 requires D loss at least 0.207510. A gain above the practical threshold 0.01 needs D loss above 0.187510. The first condition does not rule out meeting the second. With zero effect in 25% of families the others must gain 0.04 on average to reach 0.03. This is a mixture identity, not a causal estimate among voluntary readers. With adoption 0.75 and interpolation fraction f from the last rule toward the conditional mean, the expected gain is 0.75 × (2f − f²) × 0.0273338. This matches 0.01538 and 0.02050 for half and full correction. The joint decision rates require separate evidence.

### H5 · Do spontaneous alternatives occur?

The four reported counts for at least one event follow from independent Bernoulli opportunities. All four counts for 100 usable events exactly match the minimum n with Pr[Binomial(n, 0.25p) ≥ 100] ≥ 0.95. This reconstructs a compatible assumption, not a measured retention rate. At p = 1%, 32 independent opportunities have a 27.50% chance of even one raw event. If each family has several correlated opportunities, use a family-level model. H5a can measure incidence. Conditional H5c requires a baseline record with two alternatives before future evidence, blinded eligibility, separate randomization and adequate independent families. A null H1 cannot rule out conditional influence, including harmful influence.

### Repeat the checks

From this directory on CPython 3.12.16 run

```sh
python3 check.py | diff -u check.txt -
```

The first draft overflowed when converting large combinations to floats. The retained script uses log probabilities. Independent numerical verification with SciPy 1.17.0 used nbinom.ppf(0.95, 100, q) + 100 for q in {p, p/4}. All eight counts agreed. No random sampling, experimental agents or paid inference. The prior R31 recount also matched its committed CSV from the verified author archive.
