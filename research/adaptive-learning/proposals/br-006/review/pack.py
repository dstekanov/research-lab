"""Build only one allowed reading phase in a new directory outside Git."""
from pathlib import Path
from hashlib import sha256
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FILES = {
    "R1": ["PROTOCOL.md", "RUBRIC.md"],
    "R2": ["VISIBLE.md", "RUBRIC.md"],
    "R3": ["ANALYSIS.md", "scenarios.json"],
    "R4": ["QUESTION.md"],
    "R2-later": ["CHALLENGE.md", "checks.py", "plan.py", "costs.json", "scenarios.json"],
    "R3-later": ["plan.py", "costs.json", "BUDGET.md"],
    "R4-later": ["evidence.json"]
}
if __name__ == "__main__":
    role, folder = sys.argv[1:]
    names = FILES[role]
    dest = Path(folder).resolve()
    if ROOT.parents[3] in dest.parents:
        raise ValueError("Keep packets outside the checkout")
    dest.mkdir(parents=True, exist_ok=False)
    src = ROOT.parents[1]/"reviews/br006-novelty" if role == "R4-later" else ROOT/"v1"
    paths = [src/name for name in names]+[HERE/"FORM.md", HERE/(role[:2]+".md")]
    for path in paths:
        (dest/path.name).write_bytes(path.read_bytes())
    (dest/"SHA256SUMS").write_text("".join(
        f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(dest.iterdir())))
