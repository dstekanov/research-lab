# Integration replay · from a full local clone

Use the [v3 environment](../../proposals/br-003b/v3/REPRODUCE.md) and [BR-004 environment](../../experiments/br-004/REPRODUCE.md). Run from the root. These commands work without private queue records. All live flags must stay unset.

    a=research/adaptive-learning
    y=$a/reviews/2026-12-29
    sh "$a/proposals/br-003b/v3/verify.sh"
    python3 "$y/reconcile.py" --check
    python3 "$a/reviews/transfer/build.py" --check
    python3 "$a/proposals/qa/check.py" --check
    python3 "$y/render.py" --check
    python3 "$y/browser.py"
    (cd "$a/reviews/br-003b-decision" && python3 check.py | diff -u check.txt -)
    python3 research-pipeline/release.py
    git diff --check 3694bc1..HEAD
    git status --porcelain

The v3 historical supplemental audit intentionally replays the old expression detector. The repaired standard scanner also has to pass. Controller tests use offline fixtures only. BR-001 and BR-002 behavioral fits, provider probes and live literature tests are excluded.

For external inputs, use an explicit directory SOURCE with the two [BR-004 pins](../../experiments/br-004/SOURCE-MANIFEST.json) plus Jia.zip from the [pinned release](../h5c-prior-art/README.md), SHA256 6f68d68c442cae71b42a75019505f32c11a67b52fd28fa2c689a72fb856d4919.

    sh "$a/experiments/br-004/replay.sh" "$SOURCE"
    python3 "$a/reviews/h5c-prior-art/recount.py" "$SOURCE/Jia.zip" | diff -u "$a/reviews/h5c-prior-art/R31.csv" -

This reproduces the static census and printed calculations and a separate author-label recount for Jia. It cannot reconstruct missing sessions. Literature judgments and source availability are outside deterministic replay. No evaluation archive is copied into Git.
