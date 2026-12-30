# Local replay · 30 December 2026 UTC

CPython 3.11.9 standard library, Git SHA-1 repository, no RNG in the local arithmetic. Use a full-history checkout. Controller pinned by T (38f388831ee5f5cfc7baee9e63433a99781e57c5), unchanged. For the optional offline tree interaction check the existing installation used Playwright 1.49.1 and Chrome 160.0.8195.45. No downloads required by these commands.

From the repository root, in a shell with pipeline failure propagation enabled, run

```sh
set -e
set -o pipefail
export PYTHONDONTWRITEBYTECODE=1
unset RP15_LIVE NOVELTY_LIVE
a=research/adaptive-learning
q=$a/proposals/br-006
t=38f388831ee5f5cfc7baee9e63433a99781e57c5
test "$(git rev-parse HEAD:$a/reviews/br006-novelty)" = 5ffd2297a2af21ebcfbda7de332f4aeab39921eb
git diff --exit-code 04f33ce HEAD -- "$q/v1"
git diff --exit-code "$t" HEAD -- research/records.json research-pipeline
git diff --check "$t" HEAD
python3 -B "$a/proposals/qa/check.py" --check
(
  cd "$q"
  shasum -a 256 -c SHA256SUMS
  shasum -a 256 -c review/v1.sha256
  python3 -B recount.py
  for v in v1 v2
  do
    python3 -B "$v/checks.py"
    python3 -B "$v/plan.py" | cmp - "$v/costs.json"
  done
  python3 -B v2/audit.py
)
(cd research-pipeline && python3 -B -m unittest test_release test_discovery test_novelty tree.test_tree)
python3 -B research-pipeline/tree/build.py --check
python3 -B research-pipeline/release.py
python3 -B research-pipeline/tree/browser.py
git status --short
```

The release validator reads only Git history and tracked documents. It does not publish. No remote CI, live catalog probes, environment builds, model calls or private queue are needed. Exclude test_lab and test_regressions because even their mock fixtures issue prohibited lifecycle commands. The three live catalog checks are opt-in and skipped. No historical experiment or benchmark replay. The QA command only checks frozen synthetic examples. The walkthrough for [packet generation](review/README.md) uses a fresh external directory. [Input audit](2026-12-30.md) and [search boundaries](NOVELTY.md) distinguish primary verification from offline counts. External links can change.

For a clean replay use git clone --no-local --no-checkout from the local worktree to a new temporary directory, check out the precise candidate SHA detached and repeat the block. Confirm the clone has no private queue. Record the tested SHA and results outside Git. No SHA for the final verification is embedded in its own tree.
