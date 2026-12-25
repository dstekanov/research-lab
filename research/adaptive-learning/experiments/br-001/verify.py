"""Run both programs in separate interpreters and compare with frozen limits."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[3] / "setup-local" / "cannonBehavData_forDryad.zip"


def check(result, audit):
    primary = result["estimates"]["interaction"]
    second = audit["primary"]
    for term, tol in {"mean": 1e-5, "sem": 1e-5, "t": 1e-3}.items():
        delta = abs(primary[term] - second[term])
        if not delta <= tol:
            raise ValueError(f"Audit disagreement for {term}: {delta}")
        print(f"PASS  Independent {term} difference {delta:.3g}")
    for a, b in {
        "rows": "trials",
        "block_ends": "terminal_excluded",
        "nonfinite": "nonfinite_excluded_after_terminal",
        "after_oddball": "post_oddball_excluded_after_finite",
        "retained": "retained",
    }.items():
        if result["counts"][a] != audit["counts"][b]:
            raise ValueError(f"Audit count discrepancy for {a}")
    if primary["n"] != second["n"] or primary["n"] != 39:
        raise ValueError("Sample size mismatch")
    if all(s["within"] for s in result["comparison"]["interaction"].values()):
        raise ValueError("Unexpected change in published comparison")
    print(
        "PASS  Counts and independent calculation. Published t still outside tolerance."
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "results.json"
        cross = Path(tmp) / "audit.json"
        subprocess.run(
            [sys.executable, str(HERE / "analyze.py"), "--out", str(out)], check=True
        )
        subprocess.run(
            [sys.executable, str(HERE / "audit.py"), str(ARCHIVE), str(cross)],
            check=True,
        )
        check(json.loads(out.read_text()), json.loads(cross.read_text()))
        check(
            json.loads((HERE / "results.json").read_text()),
            json.loads((HERE / "audit.json").read_text()),
        )
