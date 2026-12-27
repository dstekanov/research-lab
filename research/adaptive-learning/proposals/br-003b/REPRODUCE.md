# Offline replay

Use CPython 3.11.9, [NumPy and SciPy pins](requirements.txt) in a prepared environment, no optimization flags and one CPU math thread. The reference host was macOS arm64. No network, model credentials, task samples or external corpus are required. Run from this directory. Avoid running a repository-wide study replay, which needs data outside the present scope.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -B analysis/plan.py --check
python3 -B analysis/crosscheck.py --check
python3 -B analysis/packets.py --check
python3 -B render.py --check
python3 -B -m unittest -v test_design
shasum -a 256 -c SHA256SUMS
```

The flags recompute and compare existing files. For development in a disposable copy, omit --check in the same order to regenerate CSV, verification JSON, review packets and standalone HTML. Numerical output is rounded for deterministic comparison on this stack. The primary calculation uses fixed order of scenario keys and NumPy PCG64. A different math library may change final digits. Never edit the original search freeze or the earlier committed design.

The unit tests replay RP-16 from the repository root's research-pipeline package. For a manual example from this directory use the following in a shell without automatic exit on status 1. Assessment exit 1 means unresolved priority. Brief exit 0 is expected. Neither command stages a study.

```sh
here="$PWD"
(cd ../../../../research-pipeline && python3 -B -m novelty < "$here/RP16/H4.json")
(cd ../../../../research-pipeline && python3 -B -m novelty --brief < "$here/RP16/H4.json")
```

From the repository root, offline controller and navigation checks use synthetic command fixtures, not an installed model client. Leave live flags unset. The optional browser checks require a separate Python environment with Playwright 1.49.1 and installed Chrome. Set WEB_PYTHON to that interpreter.

```sh
unset RP15_LIVE NOVELTY_LIVE
python3 -B -m unittest discover -s research-pipeline
python3 -B research-pipeline/tree/build.py --check
python3 -B research-pipeline/overview.py --check
python3 -B research-pipeline/release.py
"$WEB_PYTHON" research-pipeline/tree/browser.py
"$WEB_PYTHON" research/adaptive-learning/proposals/br-003b/browser_check.py
git diff --check
git status --short --branch
```

Use a full local clone with git clone --no-local and an empty target for release verification. Do not transfer any private queue. Original local v1 can be read with the following command from the repository root.

```sh
git show e32c9c6ee8d57f9d10ce33fe27c2f064f78c3734:research/adaptive-learning/experiments/br-003b/PROTOCOL.md
```

[Review the source log](SEARCH-LOG.md) for the scope of primary reading and mutable URL limitations. The offline tests validate local consistency and selected calculations. They cannot independently certify scientific claims or historical source content.
