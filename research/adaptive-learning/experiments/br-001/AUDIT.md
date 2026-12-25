CONCERN
## Recalculation

39 participants, 17,089 retained updates, mean 0.714766160915, SEM 0.071586931176, t(38) = 9.984590052628, two-sided p = 3.5635827 × 10⁻¹², 95% CI [0.569846, 0.859686]. Relative to the executor the absolute differences are 2.27 × 10⁻¹⁰ in the mean, 7.44 × 10⁻¹⁰ in SEM and 1.07 × 10⁻⁷ in t. All are smaller than the frozen audit limits. The difference from the article's t = 9.9 remains above 0.05.

## Method checks

A separate, fresh Codex context wrote audit.py with no access to executor code or outputs. It loaded the hash-pinned archive independently, reshaped each condition into four blocks, computed surprise in log odds and tracked run length. It maximized the cosine sum using SLSQP, then solved the scalar Bessel ratio equation for concentration. For any positive concentration the maximizing location coefficients are the same. All 39 coefficient Hessians were positive definite at the fitted solutions. This supports local optimality. Two concentrations reached 100. The optimizer and summary routines differ from the executor. Both paths share the same study, plan, NumPy angle convention and SciPy ecosystem.

The exclusion ledger agrees exactly. Of 1,360 oddballs, 12 were terminal and 29 had a terminal successor, leaving 1,319 additional exclusions. The audit retained 9,204 changepoint and 7,885 oddball updates. It retained unchanged predictions. Two errors were within floating point tolerance of 180 degrees, neither exactly antipodal in stored degrees. The historical hazard uses session-wide event information. It is unsuitable for prospective forecasting. The planned fixed-hazard contrast is similar.

## Consequences

The recalculation validates the Python primary result. The CONCERN applies to reproducing the printed statistic. Decimal truncation would give 9.9, while ordinary rounding gives 10.0. Truncation alone cannot explain all printed values, including the error slope t = 14.4 versus 14.3658. Multiplying a regressor by a constant would rescale the coefficient and SEM together under an equivalent unconstrained fit, leaving t unchanged. The estimated two-sided p rounds to the published 4 × 10⁻¹² at one significant digit. Without original fitted coefficients or an equivalent MATLAB runtime the source of the gap remains unresolved. No threshold was relaxed.

The independent agent supplied the blind calculation and technical notes. The coordinating Desktop session compared outputs and wrote this ruling. This is computational cross-checking on the same data.
