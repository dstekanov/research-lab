READY
## Commands and pins

Codex Desktop, local arm64 CPU, Python 3.11.9 with NumPy 1.26.4 and SciPy 1.14.0. Plan commit 940fa5c0e697d500a19c50321c7c51e3f2cb24c6 preceded fitting. The source checks passed, including SHA-256 62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6. The run is deterministic. From the experiment directory use the following commands.

```sh
python3 sources.py --download
python3 analyze.py --out results.json
```

## Observations

All 117 fits converged. Of 18,720 trials, 312 block termini, zero additional nonfinite rows and 1,319 further post-oddball trials were removed. 17,089 updates remained. Two concentration estimates reached bounds per model. No coefficient reached a bound. The primary mean was 0.71476616, SEM 0.07158693, t(38) = 9.984590, p = 3.564e-12. The mean and SEM meet their limits. The t difference of 0.084590 exceeds 0.05. Directional agreement survives with nominal supplementary intervals above zero for changepoints and below zero for oddballs. The pooled surprise interval includes zero. See results.json for all terms and tolerance decisions.

## Deviations and costs

No change to the frozen analysis. Timed execution on 2026-12-25 UTC ran from 20:38:34 to 20:38:37, about 3.1 seconds wall time. No paid inference API or external compute service. Subscription usage and billing were not measured. The first source intake failed and is retained separately.

## Limitations

This is partial numerical agreement. The within-context mean difference matches the main contrast to 1.5e-9. Fixed hazard gives t = 9.990187, failing the same numeric comparison. Two errors were antipodal, one retained. Code uses the specified complex quotient. Differences in display conventions or optimization remain possible. No MATLAB run or new participants. READY describes completion of the calculation only.
