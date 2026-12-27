"""BR-002. Fit selection variants on immutable full-history predictors."""

import argparse
import hashlib
import json
import platform
import re
import sys
import time
import zipfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import scipy
from scipy import stats

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "br-001"
PINS = {
    "analyze.py": "b3e1461f0b9c7f062ef1bcf36ca5c1724342f3e343f7582163a57f6604ad8594",
    "sources.py": "e4f46ea1466d8df2d1d7a6936efe3dce61e47e836fbae4a1293e882c36bdd9a9",
    "results.json": "33b1479addead8fe1159203b32d4c2c79996c35528936f2bcbb4ee6ffdbe0f38",
}
for filename, sha in PINS.items():
    if hashlib.sha256((PARENT / filename).read_bytes()).hexdigest() != sha:
        raise ValueError(f"Changed BR-001 dependency: {filename}")

sys.path.insert(0, str(PARENT))
try:
    import analyze as parent
    from sources import ARCHIVE_SHA, ROOT, ZIP, require
finally:
    # Do not shadow this experiment's render.py and verify.py in callers.
    sys.path.pop(0)

ARCHIVE = ROOT / "setup-local" / ZIP
SEED = 20261227
MASKS = 100
MARGIN = 0.07
TOL = {"mean": 1e-5, "sem": 1e-5, "t": 1e-3}


@dataclass(frozen=True)
class Session:
    x: np.ndarray
    separate: np.ndarray
    response: np.ndarray
    cp: np.ndarray
    a: np.ndarray
    b: np.ndarray


def prepare(d):
    """Expose BR-001's full arrays before selection. Cross-check in tests."""
    cp = d["cond"] == "main"
    starts = np.r_[True, np.diff(d["block"]) != 0]
    require(np.array_equal(np.flatnonzero(starts), np.arange(0, 480, 60)), "Blocks")
    # Block labels restart at the context switch. Use contiguous positions.
    require(
        all(np.unique(v).size == 4 for v in np.split(d["block"], 2)),
        "Blocks per context",
    )
    require(
        cp.sum() == 240 and np.all(cp[:240] != cp[240:]) and np.all(cp[:240] == cp[0]),
        "Context order",
    )
    p = np.deg2rad(d["pred"])
    e = parent.angle(np.deg2rad(np.where(d["outcome"] == 360, 0, d["outcome"])), p)
    y = np.r_[parent.angle(p[1:], p[:-1]), np.nan]
    hazard = (np.nanmean(d["cp"]) + np.nanmean(d["oddBall"])) / 2
    r, s = parent.beliefs(e, cp, starts, 1 / d["sigma"], 1 / d["driftConc"], hazard)
    c, r, s, hit = (v - v.mean() for v in (cp, r, s, d["hit"]))
    x = np.column_stack((np.ones_like(e), e, e * c, e * r, e * s, e * s * c, e * hit))
    sep = x.copy()
    sep[:, 4] = e * s * (~cp)
    sep[:, 5] = e * s * cp
    valid = np.isfinite(y) & np.isfinite(x).all(axis=1)
    a, counts = parent.selection(starts, d["oddBall"], valid)
    b = valid & ~np.r_[starts[1:], True]
    require(counts["nonfinite"] == 0 and b.sum() == 472, "Invalid row in eligible set")
    require(
        np.all(a <= b) and np.array_equal(a[cp], b[cp]),
        "Restoration outside oddball blocks",
    )
    for array in (x, sep, y, cp, a, b):
        array.setflags(write=False)
    return Session(x, sep, y, cp, a, b), counts


def load(path):
    # parent.records verifies archive pins, CRCs, unique IDs and matched contexts.
    sessions, totals = [], Counter()
    for record in parent.records(path):
        session, counts = prepare(record)
        sessions.append(session)
        totals.update(counts)
    with zipfile.ZipFile(path) as archive:
        names = sorted(
            n
            for n in archive.namelist()
            if re.fullmatch(r"cannonBehavData_forDryad/ADL_[^/]+_\d+\.mat", n)
        )
    require(len(names) == len(sessions) == 39, "Cohort")
    digest = hashlib.sha256("".join(n + "\n" for n in names).encode()).hexdigest()
    totals.pop("retained")
    require(
        dict(totals)
        == dict(rows=18720, block_ends=312, nonfinite=0, after_oddball=1319),
        "Selection ledger",
    )
    counts = dict(participants=len(sessions), **totals)
    for arm, expected_odd in [("a", 7885), ("b", 9204)]:
        cp = sum(int((getattr(d, arm) & d.cp).sum()) for d in sessions)
        odd = sum(int((getattr(d, arm) & ~d.cp).sum()) for d in sessions)
        require((cp, odd) == (9204, expected_odd), "Context counts")
        counts[arm.upper()] = dict(retained=cp + odd, changepoint=cp, oddball=odd)
    return sessions, counts, digest


def random_mask(session, rng, digest):
    """One participant's C mask. Consume draws only for the four oddball blocks."""
    keep = session.b.copy()
    for start in np.flatnonzero(~session.cp[::60]) * 60:
        window = slice(start, start + 59)
        require(keep[window].all(), "Ineligible position in randomization frame")
        k = int((~session.a[window]).sum())
        keep[start + rng.choice(59, size=k, replace=False)] = False
        digest.update((~keep[window]).astype(np.uint8).tobytes())
    require(
        np.array_equal(
            keep.reshape(8, 60).sum(axis=1), session.a.reshape(8, 60).sum(axis=1)
        ),
        "Block counts",
    )
    require(
        np.array_equal(keep[session.cp], session.b[session.cp])
        and np.all(keep <= session.b),
        "Invalid C mask",
    )
    return keep


def decision(ci):
    lo, hi = ci
    if lo > MARGIN:
        return "material inflation"
    if hi < -MARGIN:
        return "material attenuation"
    if lo > -MARGIN and hi < MARGIN:
        return "practical stability"
    return "inconclusive"


def paired(a, b):
    delta = a - b
    leave_out = (delta.sum() - delta) / (len(delta) - 1)
    estimate = parent.summarize(delta)
    mean = estimate["mean"]
    return dict(
        **estimate,
        median=np.median(delta),
        dz=mean / estimate["sd"],
        percent_of_B=100 * mean / b.mean() if b.mean() else None,
        positive=int((delta > 0).sum()),
        negative=int((delta < 0).sum()),
        zero=int((delta == 0).sum()),
        same_sign=int((np.sign(a) == np.sign(b)).sum()),
        leave_one_out=dict(
            min=leave_out.min(),
            max=leave_out.max(),
            max_change=np.abs(leave_out - mean).max(),
        ),
        margin=MARGIN,
        decision=decision(estimate["ci95"]),
    )


def summarize_controls(differences, observed):
    values = np.asarray(differences)
    n = len(values)
    require(n == MASKS and np.isfinite(values).all(), "Missing reference values")
    hits = int((np.abs(values) >= abs(observed)).sum())
    interval = stats.binomtest(hits, n).proportion_ci(0.95, method="exact")
    return dict(
        n=n,
        first_seed=SEED,
        last_seed=SEED + n - 1,
        mean_differences=differences,
        mean=values.mean(),
        sd=values.std(ddof=1),
        mcse=stats.sem(values),
        quantiles=np.quantile(values, [0.025, 0.5, 0.975], method="linear").tolist(),
        absolute_tail_count=hits,
        fraction=hits / n,
        exact_ci95=list(interval),
    )


def fit_arm(sessions, masks, started, restored=False):
    primary, separate, errors = [], [], []
    post, other = [], []
    for d, keep in zip(sessions, masks, strict=True):
        require(time.process_time() - started < 1800, "CPU budget")
        x, y = d.x[keep], d.response[keep]
        theta = parent.fit(x, y)
        primary.append(theta)
        separate.append(parent.fit(d.separate[keep], y))
        loss = 1 - np.cos(y - x @ theta[1:])
        errors.append(loss)
        if restored:
            post.append(loss[~d.a[keep]])
            other.append(loss[d.a[keep] & ~d.cp[keep]])
    primary, separate = np.array(primary), np.array(separate)
    diagnostics = {}
    for name, params in (("primary", primary), ("separate", separate)):
        diagnostics[name] = dict(
            converged=len(params),
            kappa_low=int((params[:, 0] <= 0.000101).sum()),
            kappa_high=int((params[:, 0] >= 99.999999).sum()),
            coefficients=int((np.abs(params[:, 1:]) >= 4.999999).sum()),
        )
    dispersion = dict(all=np.concatenate(errors).mean())
    if restored:
        dispersion.update(
            restored=np.concatenate(post).mean(),
            other_oddball=np.concatenate(other).mean(),
        )
    interaction = primary[:, 6]
    return interaction, dict(
        interaction=parent.summarize(interaction),
        oddball=parent.summarize(separate[:, 5]),
        changepoint=parent.summarize(separate[:, 6]),
        dispersion=dispersion,
        fits=diagnostics,
    )


def check_baseline(a):
    baseline = json.loads((PARENT / "results.json").read_text())["estimates"][
        "interaction"
    ]
    errors = {key: abs(a[key] - baseline[key]) for key in TOL}
    require(
        all(value <= TOL[key] for key, value in errors.items()),
        "BR-001 interaction mismatch",
    )
    return errors


def analyze(archive):
    started = time.process_time()
    versions = dict(
        python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__
    )
    require(
        versions == dict(python="3.11.9", numpy="1.26.4", scipy="1.14.0"),
        "Use the frozen versions",
    )
    sessions, counts, pairing = load(archive)
    a, arm_a = fit_arm(sessions, [s.a for s in sessions], started)
    errors = check_baseline(arm_a["interaction"])
    print("PASS  A matches BR-001 before restoration or random deletion", flush=True)
    b, arm_b = fit_arm(sessions, [s.b for s in sessions], started, restored=True)
    primary = paired(a, b)
    digest = hashlib.sha256()
    differences, masks = [], []
    for m in range(MASKS):
        rng = np.random.Generator(np.random.PCG64(SEED + m))
        keep = [random_mask(s, rng, digest) for s in sessions]
        c, arm_c = fit_arm(sessions, keep, started)
        masks.append(dict(seed=SEED + m, **arm_c))
        differences.append((c - b).mean())
    reference = summarize_controls(differences, primary["mean"])
    require(time.process_time() - started < 1800, "CPU budget")
    return dict(
        versions=versions,
        archive_sha256=ARCHIVE_SHA,
        pairing_sha256=pairing,
        masks_sha256=digest.hexdigest(),
        counts=counts,
        baseline_absolute_differences=errors,
        A=arm_a,
        B=arm_b,
        paired=primary,
        controls=reference,
        C=masks,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", type=Path, default=ARCHIVE)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    data = json.dumps(analyze(args.archive), indent=2, allow_nan=False) + "\n"
    with args.out.open("x", encoding="utf-8") as f:
        f.write(data)
