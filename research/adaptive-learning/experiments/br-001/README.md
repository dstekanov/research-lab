# BR-001 · How surprise changes the next prediction

**The direction reproduced. Exact agreement at the planned precision failed.** In the original sample the mean change in the signed error slope with surprise was positive for changepoints and negative for oddballs. The primary contrast was 0.71477 (95% CI 0.56985 to 0.85969). The independent calculation agrees. The difference between our t statistic and the printed value remains unresolved.

![Effects of surprise in the two contexts with participant-level confidence intervals](contexts.svg)

[HTML report](report.html) · [Frozen plan](PLAN.md) · [Literature and source review](SCOUT.md) · [Inventory](ARTIFACTS.md) · [Strategy](STRATEGY.md)

## Publication comparison

| Quantity | Paper | Recalculated | Precommitted check |
|---|---:|---:|---|
| Primary mean | 0.71 | 0.714766 | Pass ±0.005 |
| Primary SEM | 0.07 | 0.071587 | Pass ±0.005 |
| Primary t(38) | 9.9 | 9.984590 | Fail ±0.05 |
| Two-sided p | 4 × 10⁻¹² | 3.564 × 10⁻¹² | Descriptive |
| Changepoint mean | 0.38 | 0.384463 | Pass ±0.005 |
| Oddball mean | −0.33 | −0.330303 | Pass ±0.005 |

[Figure 2F and supplement 1](https://elifesciences.org/articles/46975#fig2) are the targets. In all, 6 of 20 printed mean, SEM and t targets missed their limits. See [results.json](results.json) under comparison and the full HTML table for the secondary mismatches. No omitted coefficient or visual bin enters the primary comparison. The pooled surprise interval includes zero.

## Reproduce from a clean checkout

Use Python 3.11.9. From the repository root on macOS or Linux run the following commands. The source check downloads public metadata, article XML, four author scripts and only the pinned behavioral archive. All downloads are ignored by Git.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m unittest discover -s research-pipeline -v
cd research/adaptive-learning/experiments/br-001
python -m pip install -r requirements.txt
python sources.py --download
python verify.py
python -m unittest -v test_analysis
python render.py
git diff --exit-code
```

The verification script runs [analyze.py](analyze.py) and [audit.py](audit.py) in separate interpreters. Tests compare the primary program with saved aggregates. Four archive tests skip when data are missing, so verify the download first. To retain a fresh pair of output files, run these commands in the experiment directory.

```sh
python analyze.py --out ../../../../.local/recalculated.json
python audit.py ../../../../setup-local/cannonBehavData_forDryad.zip ../../../../.local/rechecked.json
```

[render.py](render.py) rebuilds the two SVGs and the standalone HTML from reviewed JSON and the narrative template. The narrative records this run's fixed numbers. Review it independently if data or analysis change.

## Review trail

- [Execution](EXECUTION.md) and [group estimates](results.json) cover the primary model, separate terms and fixed hazard.
- [Independent procedure](INDEPENDENT.md), [audit estimates](audit.json) and [methods ruling](AUDIT.md) describe the second calculation. It independently refit the primary model only.
- [Scientific review](SCIENCE.md) assessed the claim without the audit packet. [Referee review](REFEREE.md) sustained the primary discrepancy. [Proposals](IDEAS.md) are unexecuted.
- [Session note](../../sessions/2026-12-25.md) documents roles and AI assistance. This is a same-data reproduction with separate AI contexts, shared software and no live MATLAB run. No independent human peer review or new empirical sample is claimed.
