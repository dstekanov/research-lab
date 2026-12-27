# Independent pre-launch mathematical review

**Finding.** Under the specified equal I/P scoring law, the first affected forecast after separation is row 19. One recent bit suffices to choose the more likely outcome. Full history lowers expected Brier loss from **0.20484375 to 0.177509950193** by calibrating confidence in that bit. A single binary summary of earlier observations recovers about 95.06% of that reduction. These are distributional calculations. Neither arm's behavior nor their difference has been measured.

## Scope and visible inputs

I read the supplied TASK.md and law.md and verified their SHA256SUMS. The assignment and clarification specified the first affected A forecast, equal I/P weighting, single-coordinate Brier loss only, all raw suffix lengths at 19 and later moments. I use the loss (p − y)² for a probability of 1. I integrate over fresh families and one uniformly weighted member of the I/P pair. Linearity gives the same expectation for a within-family mean of two losses. The pair shares draws, so it supplies one independent family, even when scored twice. S is excluded throughout.

An oracle here knows the generative law and the position being scored. It sees the current symbol and either all completed raw rows or the last s completed raw rows, without a store carrying earlier information. Symbol names have no predictive content. No world labels, hidden reliability, sibling observations, future outcomes or prior forecasts enter the predictions. One explicitly labeled oracle additionally knows reliability for comparison. The suffix restriction is an analytic comparison. The law gives both arms the full raw ledger, and it does not say the learner knows the generating law.

## Derivation for the primary forecast

For any visible information F, write a = Pr(Y = 1 | F) and v(a) = a(1 − a). Conditional expected loss is v(a) + (p − a)². The unique optimal probability is a, and its expected loss is E[v(a)]. For nested information, the reduction is the expected squared difference of the two optimal probabilities.

Let H be the old A majority and W be 0 for I and 1 for P. Equal weighting makes W an independent fair bit. Both paths reveal X17 = 1 − H. The new majority G = H xor W is uniform independently of H, reliability R and the old observations. Given G and R, A outcomes from row 18 onward are independent ordinary draws on a single path. The complement coupling across paths preserves this marginal law. B has independent parameters and errors, so it drops out for A.

At row 18 even the full conditional probability is 1/2. Write b = X18. For each r and every older history, b is fair, so it leaves the reliability posterior unchanged. Given b and r, G = b with probability r. Consequently the chance of repeating b at row 19 is

    q(r) = r² + (1 − r)²
    q(.60) = .52,   q(.95) = .905.

The mean repeat probability is 57/80 = .7125. It differs from the mean reliability .775 and from q(.775). The second draw can repeat the first through two errors as well as two successes.

For any nonempty raw suffix at row 19, n = max(0, floor((s − 2)/2)) old ordinary A outcomes remain. When n > 0, row 17 is present and H is known. Let k count these n outcomes unequal to X17. For n = 0 set k = 0. Write

    L_r = r^k (1 − r)^(n − k)
    π_nk = choose(n,k) (L_.60 + L_.95) / 2
    w_nk = L_.95 / (L_.60 + L_.95)
    Q_nk = .52 + .385 w_nk.

Then π is the probability of k, w the posterior high-reliability probability, and Q the conditional repeat probability. The forecast of 1 is Q for b = 1 and 1 − Q for b = 0. Expected loss is Σ_k π_nk v(Q_nk). No history gives 1/2 and loss 1/4. A suffix of the last m A outcomes alone gives the same formula with n = max(0, m − 2) when m ≥ 1. For example, the last four A outcomes give risk .192919969, while the last four raw rows give .198335663.

| Raw rows s | Old A count n | Optimal Brier loss |
|---:|---:|---:|
| 0 | 0 | 0.250000000 |
| 1–3 | 0 | 0.204843750 |
| 4–5 | 1 | 0.198335663 |
| 6–7 | 2 | 0.192919969 |
| 8–9 | 3 | 0.188738051 |
| 10–11 | 4 | 0.185569020 |
| 12–13 | 5 | 0.183057111 |
| 14–15 | 6 | 0.180931400 |
| 16–17 | 7 | 0.179084369 |
| 18 | 8 | 0.177509950 |

**Hand check.** With only one old A plus the anchor at 17, the old bit matches H with probability 31/40. The posterior high-reliability weights are 19/31 for a match and 1/9 otherwise. Substitution gives a weighted risk of 1106713/5580000. With no old A, v(57/80) = 1311/6400. With R supplied, the mean of v(.52) and v(.905) is 13423/80000 = .1677875. The full risk lies between those last two. Its gain over the one-row suffix equals Var(Q_8K) = .02733379980746. Its excess over the R oracle equals .385² E[w_8K(1 − w_8K)] = .00972245019254.

## Compression and simple alternatives

At fixed n, increasing k by one multiplies the posterior odds by 38/3. All Q values are distinct and above one half. The two b orientations lie on opposite sides of one half, so (b,k) is minimal up to relabeling for the exact forecast at fixed n. At n = 8 all 18 predictive classes have positive mass. This is a one-decision statistic, with no claim about the minimum state needed to update it online. b alone always gives the same winning class. If X17 is available, the posterior probability of P is E[R | k] when b = X17 and 1 − E[R | k] otherwise. A solver can forecast optimally without computing that branch probability. Under the supplied coupling b and Y19 both complement across I and P, while k stays fixed. Any rule that complements its prediction as b flips with k fixed, including the full optimum, therefore incurs exactly equal losses on these paired continuations. This equality need not hold for arbitrary or stochastic solvers.

The synthetic contrast k = 4 versus k = 8 with b = 1 and the same X17 changes the full forecast from .52058983 to .89549344. The most recent three rows can be identical across these histories. A window of three cannot distinguish them.

| Row 19 rule | Expected Brier loss |
|---|---:|
| Forecast .5 | .250000000 |
| Copy row 17 with certainty | .500000000 |
| Copy row 18 with certainty | .287500000 |
| Mean of rows 17 and 18 | .268750000 |
| Mean of all ten completed A outcomes | .291250000 |
| Repeat b with probability .775 | .208750000 |
| Repeat b with probability .7125 | .204843750 |
| Choose the more probable reliability and use q(r) | .179913812 |
| Use b and the flag k ≥ 7 | .178859033 |
| Use b and absolute old A imbalance only | .177988651 |
| Full optimum | .177509950 |

For the flag, pool π-weighted Q within each group. Repeat b with probability .5431779467 below seven and .8659632776 otherwise. The reliability mode also switches at seven, but its plug-in probabilities are .52 and .905. For absolute imbalance, pool by |2k − 8|, computable from the first eight A bits without the value at 17. The unrounded rules use exact conditional means in the code. For hard majority rules in rules19.csv, ties predict .5. The old majority uses the eight ordinary A outcomes and the all-A majority uses ten. Every row of that table is evaluated against the same Y19.

## Timing and interpretation

The only run of three identical symbols, including the current query, ends at 19. Even without a clock this identifies the target on this template. A fixed procedure can count old A bits opposite the penultimate A and calibrate the last A using the table. The rule needs no explicit detection of a regime, durable note, or model of the sibling. A constant repeat confidence on the latest same-symbol observation is even simpler. With the full raw ledger available, an ideal forecaster can recompute the statistic in either arm. A store derived solely from that ledger and independent private randomness cannot improve its Bayes risk. Persistence might still affect computation, cues and behavior. The information comparison gives no effect estimate, sign prediction or bound on the observed arm contrast between imperfect solvers.

Before 17, for either symbol, use posterior weights on its majority h and reliability r proportional to the prior times u^j(1 − u)^(m − j), with u = r if h = 1 and 1 − r otherwise, for j ones in m retained same-symbol trials. Predict the weighted mean of u. For B, r = .85 and this continues throughout. At 17 predict the posterior mean of 1 − H instead, giving full I/P risk .094204164062. The next forecast at 18 is common and fair.

For later A forecasts count n old A outcomes with k matches to H and m retained A observations from 18 onward with j ones. A raw suffix that reaches an old A necessarily includes 17. With no old A use n = k = 0. For each r and new majority g, let u = r if g = 1, else 1 − r. Give (r,g) weight proportional to L_r u^j(1 − u)^(m − j) under the uniform joint prior. Predict the weighted mean of u. To compute the risk, average v of this prediction over k,j using the sum of these weights times choose(n,k) choose(m,j) / 4. The formula includes row 18 with m = 0.

| A position | Raw suffix starting at 18 | Full history | Last raw row only |
|---:|---:|---:|---:|
| 19 | .204843750 | .177509950 | .204843750 |
| 21 | .186622807 | .166156961 | .250000000 |
| 23 | .176316845 | .158660959 | .250000000 |
| 25 | .169857764 | .155761207 | .250000000 |

The last raw row is B at the later positions. Keeping the latest **A** alone still gives .20484375 at each of those positions. Additional A observations from row 18 onward increasingly inform reliability without the earlier prefix. All suffixes at all positions appear in suffix.csv.

## Verification, uncertainty and falsifiers

The first path uses rational arithmetic over counts. A separate floating-point path enumerates the 16,384 binary A strings and 4,096 binary B strings, weighting by the original latent states and explicit I/P flip. It groups completed bits by suffix, obtains conditional probabilities, and scores squared errors directly. This is finite summation, with no sampled families, locked seeds, service requests, or behavioral data. Maximum absolute differences were 1.67 × 10⁻¹⁶ over 351 position and suffix combinations and 1.12 × 10⁻¹⁶ or less over 14 rules. The script checks mass, monotonicity, variance identities and agreement within 10⁻¹¹. Exact fractions accompany rounded results. There is no Monte Carlo uncertainty.

Unequal I/P weights, pooling S, dropping misleading prefixes, changing R across the break, leaking sibling information or using dependent ordinary errors require rederivation. Under the supplied law, a dependence of b on pre-18 history in the exact mixture, any change of the optimal winning bit with k, or failure of the two summations to agree would falsify this calculation. An observed solver may differ from every rule here. Similar aggregate loss alone cannot identify its mechanism.

The calculation ran locally under CPython 3.11.9 and NumPy 1.26.4 using the command `python3.11 -B output/review.py output`. To reproduce from the packet root use `python3.11 -B output/review.py NEW_DIRECTORY` with a fresh directory name. The script writes posterior19.csv, rules19.csv and suffix.csv. The first records the nine full-history calibration classes. The other two include exact risk, its decimal value, the direct calculation, absolute discrepancy, and signed excess over the full-information optimum. The output SHA256 manifest uses paths relative to this report. Verify in this directory with `shasum -a 256 -c SHA256SUMS`.


## Freeze record

Input digests verified before freezing (SHA256).

```
8b3e9ff1efb620f30b79e01581b02ed136230e0ce749d3b8503dda1e13bba7e4  TASK.md
4668af3490161a1f8b8ca08e1c88c0dfec6f4ab2171e70c37e10cf2ad3aa3465  law.md
```

Independent review frozen at 2026-12-27T23:56:36Z.
