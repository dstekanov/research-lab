READY

## Claim to evidence

The [aggregate results](results.json) meet the [frozen plan’s](PLAN.md) directional criterion and miss its numerical criterion. After 312 block endings and 1,319 post-oddball exclusions, 17,089 signed circular updates remained. The unit of inference was the participant (39 people). The interaction measures how much more strongly model surprise modulates the signed error slope in the changepoint condition than in the drifting oddball condition.

The mean contrast was 0.71477 (SEM 0.07159, 95% CI 0.570 to 0.860). Both estimates meet the published precision targets of 0.71 and 0.07. Their unrounded ratio gives t(38) = 9.98459, exceeding the published 9.9 by 0.08459 against a tolerance of 0.05. The two-sided p = 3.56 × 10⁻¹² is close to the caption’s 4 × 10⁻¹².

Separate fits support both signs. Nominal 95% intervals were 0.284 to 0.485 for changepoints and −0.431 to −0.229 for oddballs. Their means differ by 0.71477, as expected from reparameterizing the same design. The pooled interval (−0.043 to 0.097) leaves room for a small common effect.

## Prior work

[Nassar, Bruckner and Frank (2019), Figure 2F and supplement 1](https://elifesciences.org/articles/46975#fig2) already report this pattern. The [scout](SCOUT.md) traces the [authors’ code](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/tree/ed500ff28129c7d9a021fe167782bc07ebf7c23d) to centered binary context coding. Rescaling context alone would change coefficient units while preserving the t ratio.

In a local Codex review using Python, I checked the aggregate arithmetic against the [executor’s transcribed targets](analyze.py). Truncation toward zero matches all six misses, including the context mean and SEM and the uncertainty, hit, changepoint and interaction t values. It also turns the error t of 14.366 into 14.3, conflicting with 14.4. A uniform truncation rule therefore cannot reconcile the table. The packet contains neither MATLAB output nor an independent refit.

## Strongest warranted claim

The Python port recovers the published directional pattern in the original sample. A constant rate or shared surprise response alone predicts zero contrast under this model. Fixing hazard at 0.14 preserves the contrast (0.71149, t = 9.99019), weakening an explanation based solely on retrospective event rates. Both analyses retain label-based exclusions and full-session centering. This supports retrospective measurement reuse with the numerical discrepancy disclosed. It establishes neither predictive superiority on unseen trials nor a rule for revising agent memory.
