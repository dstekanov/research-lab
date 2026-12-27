READY

# BR-002 · Larger estimate under exclusion, practical importance unresolved

## Commands and pins

Attempt E1 · 2026-12-27 UTC. Codex Desktop with local arm64 CPU, Python 3.11.9, NumPy 1.26.4 and SciPy 1.14.0. The [frozen plan](https://github.com/dstekanov/research-lab/commit/f95af519c7b2c45ddd264bcacf9242ef60a40c0d) and owner-scope approval preceded [implementation](https://github.com/dstekanov/research-lab/commit/c18208ebc2e303a1c50c9716c1b9ad3fbaede53e) and fitting. The original [article, scripts and behavioral file](../br-001/ARTIFACTS.md) passed the parent source checker. Archive SHA-256 was `62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6`. In this experiment directory, with P the pinned Python executable and Z the verified ZIP path, the run used

```sh
(cd ../br-001 && shasum -a 256 -c SHA256SUMS)
BR002_ARCHIVE="$Z" "$P" -B -m unittest -v test_sensitivity
/usr/bin/time -p "$P" -B sensitivity.py --archive "$Z" --out results.json
BR002_ARCHIVE="$Z" "$P" -B -m unittest -v test_sensitivity
```

The output argument must be a new path. [Reproduction instructions](REPRODUCE.md) keep the published copy intact. Each C mask used a separate NumPy PCG64 generator with integer seed 20261227 + m, m = 0…99, without replacement within participant and oddball block. The [plan](PLAN.md) specifies draw order and digest encoding. [results.json](results.json) stores the pairing and mask fingerprints, aggregated estimates and diagnostics. All comparisons below refer to this file.

## Observations

**Selection and baseline.** Among 39 participants and 18,720 observations, 312 terminal positions and zero further nonfinite rows left 18,408 eligible updates. Arm A removed 1,319 additional updates after oddballs, retaining 7,885 oddball and 9,204 changepoint updates. Arm B restored those 1,319 updates only. Each C mask matched A's deletion counts in every block. A reproduced the saved BR-001 primary mean, SEM and t exactly before either comparison was fitted. See `counts` and `baseline_absolute_differences`.

**Arm estimates.** Each interval uses 39 participant coefficients, with 38 degrees of freedom. The interaction measures the difference in how surprise changes the signed prediction-error slope. Each context slope comes from a separate parameterization. The changepoint rows stay fixed but shared regression terms are refitted. See `A`, `B` and the 100 sets of group statistics under `C`.

| Estimate | A · original, mean [95% CI] | B · restored, mean [95% CI] |
|---|---|---|
| Interaction | 0.714766 [0.569846, 0.859686] | 0.661562 [0.516996, 0.806127] |
| Changepoint | 0.384463 [0.284414, 0.484513] | 0.382203 [0.284111, 0.480294] |
| Oddball | −0.330303 [−0.431359, −0.229246] | −0.279359 [−0.378282, −0.180436] |

**Paired result.** The mean A − B was **+0.053204** (95% CI 0.032308 to 0.074101). Median 0.042990, SD 0.064463, SEM 0.010322, paired t(38) = 5.15432, two-sided p = 8.19 × 10⁻⁶, d<sub>z</sub> = 0.82535. Exclusion increased the estimated interaction by 8.04% of the restored mean (100 × mean difference / mean B). The difference was positive in 31 people, negative in eight and zero in none. All 39 retained their own interaction sign across arms. Leaving one person out at a time yielded means from 0.047609 to 0.057103, with largest absolute shift 0.005595. See `paired`.

**Decision.** The interval excludes zero but crosses +0.07. The frozen practical verdict is **inconclusive**. The data support a larger estimate after exclusion. Both practical stability and material inflation remain plausible at the proposed scale. The exploratory ±0.07 margin came from [IDEAS.md](../br-001/IDEAS.md) after BR-001. It lacks independent validation. We performed no formal equivalence test.

**Random deletion.** Across the 100 matched C − B means the average was 0.000391, SD 0.007598, Monte Carlo SE 0.000760. The 2.5th, 50th and 97.5th percentiles were −0.013165, 0.000492 and 0.015396. Zero of 100 absolute shifts reached the observed magnitude. The exact binomial 95% interval for that simulation fraction was [0, 0.03622]. This describes finite simulation uncertainty conditional on this sample and deletion scheme. It cannot establish a zero tail probability or serve as a second participant-level test. See `controls`.

**Diagnostics.** Row-weighted mean 1 − cos(residual) under the primary model was 0.039317 in A and 0.042945 in B. Under the same B fits it reached 0.086171 on restored rows versus 0.049233 on other oddball rows. All 39 fits per parameterization converged in each arm and mask. Two concentration estimates per set of 39 reached 100. No lower concentration or coefficient bound was hit. See `dispersion` and `fits` in each arm and mask.

## Deviations and costs

No change to the plan. Input inspection confirmed block labels restart at the context switch. The analysis used the eight contiguous runs as specified. All eight initial checks passed both before and after fitting. The run took 12.78 seconds wall time (19:59:14–19:59:26 UTC, whole-second clock stamps), 13.08 seconds user CPU and 1.21 seconds system CPU. No paid inference API or external compute service. Subscription usage and cost were not measured.

## Limitations

The qualitative result survived restoration, consistent with the [article's methods](https://elifesciences.org/articles/46975) and the [code comment on dispersion](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/blob/ed500ff28129c7d9a021fe167782bc07ebf7c23d/nassarBrucknerFrank2019_analysis.m#L311-L322). Our circular loss summarizes residual spread around zero and can also respond to bias. Random deletion matches counts, leaving temporal dependence, surprise and recovery patterns uncontrolled. No mechanism or motive follows from this contrast. Historical hazard estimates use the full session. These exploratory comparisons reuse the original participants. No additional independent sample or MATLAB runtime was available. The original [BR-001 t discrepancy](../br-001/REFEREE.md) remains open.
