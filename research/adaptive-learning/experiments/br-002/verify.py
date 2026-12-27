"""Compare two frozen, independently derived aggregates or rerun both implementations."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import sensitivity as s


def crosscheck(result, audit):
    if result["counts"] != audit["counts"]:
        raise ValueError("Selection count disagreement")
    for key in ["pairing_sha256", "masks_sha256"]:
        if result[key] != audit[key]:
            raise ValueError(f"Digest disagreement for {key}")
    gaps = {}
    for arm in ["A", "B", "paired"]:
        first = result[arm] if arm == "paired" else result[arm]["interaction"]
        second = audit[arm] if arm == "paired" else audit[arm]["interaction"]
        gaps[arm] = {}
        for key, tol in s.TOL.items():
            diff = abs(first[key] - second[key])
            gaps[arm][key] = diff
            if not diff <= tol:
                raise ValueError(f"{arm} {key} discrepancy {diff}")
    left, right = (record["controls"]["mean_differences"] for record in (result, audit))
    if len(left) != s.MASKS or len(right) != s.MASKS:
        raise ValueError("Incomplete controls")
    diffs = [abs(a - b) for a, b in zip(left, right, strict=True)]
    if not all(diff <= s.TOL["mean"] for diff in diffs):
        raise ValueError("Control mean discrepancy")
    gaps["max_control_mean_gap"] = max(diffs)
    return gaps


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", type=Path, default=s.ARCHIVE)
    cli.add_argument(
        "--saved-only", action="store_true", help="Compare aggregates without rerunning"
    )
    args = cli.parse_args()
    published, independent = (read(s.HERE / f) for f in ["results.json", "audit.json"])
    print(
        "Saved absolute differences",
        json.dumps(crosscheck(published, independent), indent=2),
    )
    if args.saved_only:
        return
    with tempfile.TemporaryDirectory() as td:
        first, second = Path(td) / "results.json", Path(td) / "audit.json"
        subprocess.run(
            [
                sys.executable,
                "-B",
                s.HERE / "sensitivity.py",
                "--archive",
                args.archive,
                "--out",
                first,
            ],
            check=True,
        )
        subprocess.run(
            [sys.executable, "-B", s.HERE / "audit.py", args.archive, second],
            check=True,
        )
        result, audit = read(first), read(second)
        print(
            "Fresh absolute differences",
            json.dumps(crosscheck(result, audit), indent=2),
        )
        crosscheck(result, independent)
        crosscheck(published, audit)
        print("PASS  Fresh and saved primary estimates, sample, masks and controls")
        print(
            "Exact JSON value equality: executor",
            result == published,
            "independent",
            audit == independent,
        )


if __name__ == "__main__":
    main()
