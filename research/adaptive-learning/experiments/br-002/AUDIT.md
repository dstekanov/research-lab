READY

# BR-002 · Independent methods audit

## Recalculation

Two independent implementations read the original ZIP. The blind SLSQP fit recovered A = 0.71476616, B = 0.66156177 and paired A − B = 0.05320439, t(38) = 5.15432. The [blind calculation](INDEPENDENT.md) was frozen by SHA-256 before comparison. [Aggregate output](audit.json) digest `0b735b6db2577a7901cb4ca1583248ab0ca7223c72d23f09858945f9cfba0228`, [program](audit.py) digest `d373c7fad97953c30b8e0a8af56e85a36fe4a2764b1f8beb64fb83764631eaf6`. The notes preserve the pre-comparison state. This ruling records the comparison.

## Method checks

From this directory run `python verify.py --saved-only` against [executor output](results.json) and the audit JSON, then [rerun both](REPRODUCE.md). Counts in both conditions, the participant path digest and all sampled positions' joint digest match. The latter covers block-level sampling with the prescribed seeds. Maximum absolute difference among the 100 paired control means was 1.91 × 10⁻⁸. Absolute discrepancies for the primary estimates were

| Contrast | Mean | SEM | t |
|---|---:|---:|---:|
| A | 2.27 × 10⁻¹⁰ | 7.44 × 10⁻¹⁰ | 1.07 × 10⁻⁷ |
| B | 2.28 × 10⁻¹⁰ | 9.30 × 10⁻¹⁰ | 1.24 × 10⁻⁷ |
| A − B | 4.55 × 10⁻¹⁰ | 8.83 × 10⁻¹⁰ | 4.85 × 10⁻⁷ |

All pass the [frozen limits](PLAN.md). The independent reviewer adapted the parent audit in a separate Codex workspace with the plan, parent targets and original archive. It saw no new executor code or estimates. It used profiled concentration and a separate coefficient optimizer. Both paths retain block boundaries, compute full histories before masking, share the same input, angle convention and scientific Python libraries, and condition on retrospective labels. The audit supports local optimization and numerical agreement. It cannot rule out a shared modeling error.

## Consequences

The interval crosses +0.07. Retain the inconclusive practical verdict and report both masks. The 100 controls measure conditional simulation variability. Only 39 people enter the paired inference. The parent mismatch concerns an external printed statistic and stays open. A separate Codex reviewer calculated the independent estimates. The coordinator checked the frozen outputs and wrote this comparison.
