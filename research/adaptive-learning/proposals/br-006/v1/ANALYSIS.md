# Proposed analysis and planning inputs · v1

All thresholds are author assumptions. No owner agreement, observed rates or tariffs. Target independent eligible families from the future sampling frame. For each matched pair in S compute signed indicators, average over m slots within family then equally over n families. Extra trajectories sharing an ancestor never increase n. Volume weighting targets busy families and is sensitivity only. If independent roots cannot be recovered, stop inference.

|Estimand in S|Definition|Required one-sided bound|
|---|---|---|
|G on new delayed X|same error R minus K|lower > g = .10|
|H on new delayed O|unacceptable K minus R|upper < h = .03|
|J on X|correct K minus R|lower > g|
|L on O|correct K|lower > .90|

Requiring actual correct gains and a floor blocks a pure substitution or blanket deferral. A hidden regression provisionally costs 10 loss units, damaging a valid maintenance decision 3, unnecessary escalation 1. On 100 matched X and 100 O, demand >10 prevented masks with genuine recovery against <3 extra ordinary errors and <10 K failures. These are proposed risk limits, not an empirical utility scale. Report sensitivity to halves and doubles and full action distributions. K versus N similarity without precision leaves added value open. A narrow interval wholly inside ±.03 for both K−N correct contrasts suggests removal alone could suffice. No separate priority claim.

Each mean uses distribution-free paired family Hoeffding limits clipped to support, radius w sqrt(log(1/alpha)/(2n)), w=2 for differences, 1 for levels. Independent bounded families, fixed n, alpha=.05 each. Require all four tests (intersection-union controls a false joint pass under any one true null). No separate simultaneous coverage claim. Give exploratory Bonferroni two-sided intervals at total .05 over all extra contrasts specified for reporting, including reverse decisions below. Small n can give vacuous bounds. Show leave-one-root-out and equal versus volume weights as descriptive diagnostics only.

Score by assignment even without delivery. Keep known components. For any missing component bound the indicator both ways before averaging, then add sampling radius on each side. Support only under adverse completion. Include technical timeout, broken tool, lost response or damaged log as unknown when the action is not independently recoverable. Verified inactivity under working tools is an error. Lost assignment or breached isolation invalidates identification. Zero retries, no stopping for effects. Freeze n and cap F before launch. Take first n qualified in sealed order irrespective of results. Finish screening fixed F. Below n, stop before primary forks and report feasibility only.

|Pattern|Ruling|
|---|---|
|Every strict bound clears|Useful for S under these costs and delay|
|Upper G ≤ g|Useful gain excluded, small gain possible|
|Lower H ≥ h or upper L ≤ .90|Ordinary performance unacceptable|
|G clears but a guard fails|Mixed or unsafe, with harm taking precedence|
|Bounds straddle margins|Inconclusive, never equivalence by nonsignificance|

## Planning exercise for independent calculation

Complete-data assumptions. On X only masking or correct for the planning law, so J=G in this scenario only. Given discordance d and signed difference a, positive and negative pair probabilities (d±a)/2, total concordance 1−d (split equally on X). On O specify K correct L, reconstruct both concordant cells. Replicates have exchangeable within-family correlation rho via shared-draw mixture, independent families. For each difference use family variance (d−a²)(rho+(1−rho)/m), for L replace d−a² by L(1−L). This model is a sensitivity exercise. Use no independence across gates. Assume deterministic maximum missing fraction u of pair slots per endpoint, worst shift w u even if concentrated.

Conditional on recruitment target joint power .80. Allocate failure equally across four gates. Use one-sided Cantelli sampling deviation sqrt(variance × (1−b)/b / n) for b=(1−power)/4. Require each true slack strictly above this plus Hoeffding radius plus w u, and each radius plus w u ≤ precision e. Size for the tightest constraint. Independently sampled starts with fixed eligibility probability p. Guarantee recruitment ≥.95 by Hoeffding, Fp−n ≥ sqrt(F log(20)/2), round F upward (p=1 exact). These are sufficient caps, not optimized minima or empirical forecasts. Unconditional joint success ≥ .80 × .95 by conditioning when the conditional guarantee holds. Unknown p or dependence between roots prevents this promise.

Resource caps per start are one five-job history (20,000 input and 4,000 output tokens total), plus at most two early copies. Extended adds one directive copy per start. Per eligible family per replicate minimum 3 arms × 2 probes, expanded 6 × 5 plus 2 forced-display arms × 2 new probes. Every copy gets 4,000 input and 800 output maximum including tool traffic. Ten tool operations and five minutes per job. Two raters plus a possible third, 20 minutes each per history and 5 minutes per copy including source and action checks. Reserve 3 readers throughout. Count one terminal probe per copy, list early and directive copies separately. Bill per million input/output, reader hour and job plus preparation overhead. Unknown preparation, retries by providers and rate limits require a binding future quote or no launch. No automatic retries allowed.

Inputs in scenarios.json. Exact arithmetic check requested independently before opening the implementation.
