# Offline verification

Use a full Git clone, CPython 3.11.9, [pinned NumPy and SciPy](../requirements.txt), Playwright 1.49.1 and installed Chrome. No private queue, source downloads, working caches or model credentials required. From repository root run

```sh
sh research/adaptive-learning/proposals/br-003b/v3/verify.sh
```

[Full command sequence](verify.sh) includes the v2 regression, new CPU scripts in deterministic order, pre-disclosure reviewer regeneration in fresh temporary folders, RP-16 brief and challenge, both HTML pages, RP-17, offline controller fixtures, parent review, links and digests. For regeneration use a disposable clone, omit --check from the numerical and report scripts only. The validator keeps frozen inputs fixed. No queue command. To inspect both complete comparisons separately, from repository root run

```sh
h="$PWD/research/adaptive-learning/proposals/br-003b/h5-review"
(cd research-pipeline && python3 -B -m novelty --challenge "$h/first/output/second.json" < "$h/packet.json")
```

The unmodified release.py scanner reports a historical email-like match in statistics_check.py, blob ee511e603a590cab6c5b81bcf8d3199008e80f85 line 41. Inspect with `git show 03a4cf2:research/adaptive-learning/proposals/br-003b/v3/statistics_check.py | sed -n '41p'`. It is a matrix product with a SciPy binomial probability, now spaced explicitly. History retained. [Supplementary audit](audit.py) calls the original link/digest checks and enumerates all history hits with the same patterns, requiring precisely this reviewed hit. This is not a clean exit of the original history scanner. Never use this as release permission.

Run `git clone --no-local --single-branch --branch codex/br-003b-v3-review . NEW_DIRECTORY` from the source and run the same verification in that new clone. Exact retrieval and browser content on external sites are outside offline replay. CPU results depend on package pins. Keep live flags unset.
