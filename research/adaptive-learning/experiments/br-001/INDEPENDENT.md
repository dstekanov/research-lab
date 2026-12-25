# BR-001 independent primary recalculation

A separate Codex agent worked from the owner’s specification, the plan at `940fa5c`, the authors’ MATLAB files and the source ZIP. It had the published targets in the plan. It did not inspect the executor’s code, outputs or logs. The reviewer shared the same platform, workspace, Python stack and source material. This is an independent implementation on the same sample. It does not constitute replication in new participants or verification against a running MATLAB installation.

## Run

Use Python 3.11.9 with NumPy 1.26.4 and SciPy 1.14.0 on a local CPU. From the directory containing the independent script, with the original ZIP available there, run

```sh
python3 -B audit.py cannonBehavData_forDryad.zip audit.json
```

Both arguments accept paths. The script reads the ZIP in memory, validates length, SHA-256, MD5 and member CRCs, and writes only aggregate JSON. All fits converged on the first run. Additional count and Hessian diagnostics on the second run left the original counts and primary values unchanged.

## Independent procedure

- Read 39 paired records in counterbalanced order. Work on four blocks per context in parallel. Form differences only between adjacent positions on the same 60-trial row. Map 360° outcomes to 0° and use the argument of the complex quotient for signed angles.
- Derive the retrospective hazard from the two event rates. Propagate uncertainty in run-length units, starting at (1 − 0.99)/0.99. Evaluate posterior surprise using log odds. The variance update combines the weighted component variances with the variance of their means, adding next-trial drift only for oddballs.
- Center the four moderators across all 480 positions per participant. Form the full primary design including the error × surprise × centered changepoint term. Mask terminal transitions, nonfinite rows and within-block post-oddball positions. No update-size filter is applied.
- The zero uniform weight and constant prior leave the von Mises log likelihood equal to a function of concentration plus concentration times the sum of residual cosines. Every allowed concentration is positive. Optimize coefficients with bounded SLSQP on twice the sum of squared half-angle sines, using the analytic gradient. Start the error slope at 1 and other coefficients at 0. Concentration needs no initial value. Recover it from the mean residual cosine by solving the Bessel function ratio equation with Brent’s method or selecting the relevant bound.
- Compute the mean and sample standard deviation across the 39 primary coefficients, divide by √39 for the SEM, and use the Student t distribution with 38 degrees of freedom for a two-sided p value and 95% interval. This audit covers the prespecified primary contrast.

## Checks and findings

The 18,720 rows included 312 block terminals and zero additional nonfinite transitions. Of 1,360 oddball flags, 12 occurred on block terminals and 29 were followed by terminal positions. Removing the other 1,319 post-oddball positions retained 17,089 transitions, including 9,204 changepoint and 7,885 oddball transitions.

There were no exact 180° differences in stored degrees. Within 10⁻¹¹ degrees of 180°, two prediction errors had opposite signs, and four updates had three positive signs and one negative sign. This diagnostic includes all within-block transitions before post-oddball exclusions. No value was rounded. Among retained transitions 5,274 successive predictions were exactly equal in stored degrees. Floating-point complex division produced 5,030 exactly zero angles. A total of 5,303 were smaller than half a degree in absolute value. These definitions do not affect inclusion.

No coefficient reached its bounds. Two concentration estimates reached 100. All 39 cosine-loss coefficient Hessians were positive definite at the fitted solutions. The largest absolute projected gradient component was 1.14 × 10⁻⁵ on the summed cosine-loss scale. These diagnostics support local optima without certifying global optimality.

The interaction mean was 0.71476616, SEM 0.07158693, 95% interval [0.569846, 0.859686], t(38) = 9.984590 and p = 3.56 × 10⁻¹². Mean and SEM pass the frozen publication tolerances. The t statistic exceeds the publication target by 0.08459, outside the allowed 0.05. The primary direction is positive. Agreement with the executor must be judged separately using the frozen cross-implementation thresholds.
