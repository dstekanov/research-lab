#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset RP15_LIVE NOVELTY_LIVE
python3 -B -c 'import sys,numpy,scipy; assert sys.version_info[:3]==(3,11,9) and (numpy.__version__,scipy.__version__)==("1.26.4","1.14.0")'
for folder in .. . ../h5-review; do (cd "$folder" && shasum -a 256 -c SHA256SUMS); done
(
 cd ..
 python3 -B analysis/plan.py --check
 python3 -B analysis/crosscheck.py --check
 python3 -B analysis/packets.py --check
 python3 -B render.py --check
 python3 -B -m unittest test_design
)
for script in compare statistics_check history power costing ../h5-review/feasibility ../h5-review/rp16 render; do
 python3 -B "$script.py" --check
done
python3 -B -m unittest test_review
python3 -B replay_first.py
python3 -B browser.py
python3 -B audit.py
cd ../../../../..
python3 -B -m unittest discover -s research-pipeline
python3 -B research-pipeline/tree/build.py --check
python3 -B research-pipeline/overview.py --check
python3 -B research-pipeline/tree/browser.py
python3 -B research/adaptive-learning/proposals/br-003b/browser_check.py
(
 cd research/adaptive-learning/experiments/br-003a
 python3 -B -m unittest test_review
 python3 -B verify.py
 python3 -B render.py --check
)
git diff --check 3694bc1..HEAD
git status --short --branch
