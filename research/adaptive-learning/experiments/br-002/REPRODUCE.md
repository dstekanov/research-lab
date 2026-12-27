# Reproduce BR-002

Use the full repository, including the pinned [BR-001 dependency files](../br-001/ARTIFACTS.md), and CPython 3.11.9. Run from the repository root. The environment pins match BR-001. The source checker fetches only public source materials, metadata and the original behavioral ZIP when missing. Its checks include the article DOI, four MATLAB inputs, Dryad file identity, SHA-256, MD5, size and ZIP member CRCs. Do not substitute another version or commit downloaded files.

```sh
python3 -m venv .venv
. .venv/bin/activate
cd research/adaptive-learning/experiments/br-002
python -m pip install -r requirements.txt
(cd ../br-001 && shasum -a 256 -c SHA256SUMS)
python ../br-001/sources.py --download
shasum -a 256 -c SHA256SUMS
python -m unittest discover -v
python verify.py
python render.py
git diff --exit-code -- .
```

The default input is the repository's ignored `setup-local/cannonBehavData_forDryad.zip`. A previously verified copy can also be specified via `BR002_ARCHIVE` for tests and `--archive` for verification. Three of the 13 checks require that archive. Without it these three skip, and a fresh verification cannot complete. For a strictly offline check of existing public outputs, use `python verify.py --saved-only` followed by `python render.py`. Neither command in this offline pair performs a fresh fit.

## What to compare

[verify.py](verify.py) first compares the two saved calculations. It then invokes the primary and audit programs in separate interpreters, compares their temporary outputs with each other and with the opposite saved calculation, and reports exact JSON value equality to each respective original. Counts and both digests must match exactly. The [plan](PLAN.md) defines numerical tolerances for A, B, paired differences and all 100 reference means. Platform-level differences in floating-point operations can affect exact equality. Preserve and inspect any discrepancy, even when inside the frozen tolerances.

To retain fresh outputs in a new directory without replacing the evidence, run from this directory with a pinned local archive.

```sh
Z=../../../../setup-local/cannonBehavData_forDryad.zip
out=$(mktemp -d)
python -B sensitivity.py --archive "$Z" --out "$out/results.json"
python -B audit.py "$Z" "$out/audit.json"
python -B - "$out" <<'PY'
import sys
from pathlib import Path
from verify import crosscheck, read

path = Path(sys.argv[1])
print(crosscheck(read(path / "results.json"), read(path / "audit.json")))
PY
```

## Rebuild the figures

[render.py](render.py) reads the reviewed [aggregate JSON](results.json) and [template](template.html.in). It writes the [paired interval](shift.svg), [arm estimates](estimates.svg), [matched deletions](controls.svg) and the [self-contained report](report.html). The latter opens locally in a browser. The narrative describes this specific analysis and must be reviewed before reuse with any changed estimate. No participant-level output or network access is needed for rendering.

If a pin, sampling check, convergence requirement or comparison fails, retain the diagnostic output privately and follow the [stop rule](PLAN.md#budget-and-stop). Resolve the source or implementation problem before requesting a recorded retry. Preserve the failed attempt and original thresholds.
