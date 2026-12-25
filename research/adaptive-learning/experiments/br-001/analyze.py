"""BR-001. Behavioral fits from the archive, retaining only group estimates."""

import argparse
import json
import math
import re
import zipfile
from collections import Counter
from io import BytesIO
from pathlib import Path

import numpy as np
from scipy import optimize, special, stats
from scipy.io import loadmat

from sources import ROOT, ZIP, require, verify_zip

TERMS = [
    "intercept",
    "error",
    "context",
    "uncertainty",
    "surprise",
    "interaction",
    "hit",
]
TARGETS = {
    "error": (14.4, 0.58, 0.04),
    "context": (3.1, 0.08, 0.02),
    "uncertainty": (7.5, None, None),
    "surprise": (0.8, 0.03, 0.03),
    "interaction": (9.9, 0.71, 0.07),
    "hit": (-3.4, None, None),
    "changepoint": (7.7, 0.38, 0.05),
    "oddball": (-6.6, -0.33, 0.05),
}


def records(path):
    verify_zip(path)
    with zipfile.ZipFile(path) as z:
        files = {}
        for name in z.namelist():
            match = re.fullmatch(r"cannonBehavData_forDryad/ADL_[^/]+_(\d+)\.mat", name)
            if match:
                key = match[1]
                require(int(key) not in files, "Duplicate participant")
                files[int(key)] = (name, key)
        require(len(files) == 39, "Wrong cohort")
        for name, key in sorted(files.values()):
            keys = ["DataOddball_" + key, "DataCP_" + key]
            raw = loadmat(
                BytesIO(z.read(name)), simplify_cells=True, variable_names=keys
            )
            order = np.unique(raw[keys[1]]["cBal"])
            require(order.size == 1 and order[0] in [1, 2], "Invalid counterbalance")
            if order[0] == 2:
                keys.reverse()
            fields = "pred outcome block cond sigma driftConc hit cp oddBall".split()
            for k in keys:
                require(
                    all(np.shape(raw[k][f]) == (240,) for f in fields),
                    "Invalid dimensions",
                )
                expected = "main" if k.startswith("DataCP_") else "oddball"
                require(np.all(raw[k]["cond"] == expected), "Context mismatch")
            yield {
                f: np.concatenate([raw[k][f] for k in keys]).astype(
                    str if f == "cond" else float
                )
                for f in fields
            }


def angle(a, b):
    return np.angle(np.exp(1j * a) / np.exp(1j * b))


def beliefs(e, cp, start, variance, drift, hazard):
    """Before-trial relative uncertainty, then posterior event probability."""
    r = np.zeros_like(e)
    s = np.zeros_like(e)
    for i, err in enumerate(e):
        if start[i]:
            r[i] = 0.99
        else:
            v, prob, u, prev = variance[i - 1], s[i - 1], r[i - 1], e[i - 1]
            if cp[i]:
                var = (
                    prob * v
                    + (1 - prob) * u * v
                    + prob * (1 - prob) * (prev * (1 - u)) ** 2
                )
            else:
                run = (1 - u) / u
                var = (
                    prob * v / run
                    + (1 - prob) * v / (run + 1)
                    + prob * (1 - prob) * (prev * u) ** 2
                    + drift[i]
                )
            r[i] = var / (var + v)
        total = variance[i] / (1 - r[i])
        same = (
            (1 - hazard)
            * math.exp(-(err**2) / (2 * total))
            / math.sqrt(2 * math.pi * total)
        )
        new = hazard / (2 * math.pi)
        s[i] = new / (new + same)
    return r, s


def selection(start, odd, finite):
    terminal = np.r_[start[1:], True]
    after = (~start) & np.r_[False, odd[:-1] == 1]
    keep = ~terminal & finite & ~after
    return keep, Counter(
        rows=len(keep),
        block_ends=int(terminal.sum()),
        nonfinite=int((~terminal & ~finite).sum()),
        after_oddball=int((after & ~terminal & finite).sum()),
        retained=int(keep.sum()),
    )


def design(d, fixed=False):
    cp = d["cond"] == "main"
    start = np.r_[True, np.diff(d["block"]) != 0]
    require(
        np.array_equal(np.flatnonzero(start), np.arange(0, 480, 60)), "Block structure"
    )
    p = np.deg2rad(d["pred"])
    e = angle(np.deg2rad(np.where(d["outcome"] == 360, 0, d["outcome"])), p)
    y = np.r_[angle(p[1:], p[:-1]), np.nan]
    hazard = 0.14 if fixed else (np.nanmean(d["cp"]) + np.nanmean(d["oddBall"])) / 2
    r, s = beliefs(e, cp, start, 1 / d["sigma"], 1 / d["driftConc"], hazard)

    def center(v):
        require(np.isfinite(v).all(), "Unexpected missing moderator")
        return v - v.mean()

    c, r, s, h = map(center, (cp, r, s, d["hit"]))
    x = np.column_stack((np.ones_like(e), e, e * c, e * r, e * s, e * s * c, e * h))
    valid = np.isfinite(y) & np.isfinite(x).all(axis=1)
    mask, counts = selection(start, d["oddBall"], valid)
    counts["antipodal_errors"] = int(
        np.isclose(abs(e), math.pi, rtol=0, atol=1e-12).sum()
    )
    sep = x.copy()
    sep[:, 4] = e * s * (~cp)
    sep[:, 5] = e * s * cp
    return x[mask], sep[mask], y[mask], counts


def objective(theta, x, y):
    k = theta[0]
    resid = y - x @ theta[1:]
    cos_sum = np.cos(resid).sum()
    loss = len(y) * np.log(2 * np.pi * special.i0(k)) - k * cos_sum
    grad = np.r_[
        len(y) * special.i1(k) / special.i0(k) - cos_sum, -k * (x.T @ np.sin(resid))
    ]
    return loss, grad


def fit(x, y):
    fit = optimize.minimize(
        objective,
        [5, 0, 1, 0, 0, 0, 0, 0],
        args=(x, y),
        jac=True,
        method="L-BFGS-B",
        bounds=[(0.0001, 100)] + [(-5, 5)] * 7,
        options={"ftol": 1e-15, "gtol": 1e-9, "maxiter": 3000, "maxls": 60},
    )
    require(fit.success and np.isfinite(fit.x).all(), str(fit.message))
    return fit.x


def summarize(values):
    n = len(values)
    sem = stats.sem(values)
    mean = np.mean(values)
    tval, p = stats.ttest_1samp(values, 0)
    margin = sem * stats.t.ppf(0.975, n - 1)
    return dict(
        n=n,
        df=n - 1,
        mean=mean,
        sd=np.std(values, ddof=1),
        sem=sem,
        t=tval,
        p=p,
        ci95=[mean - margin, mean + margin],
    )


def compare(estimates):
    rows = {}
    for term, refs in TARGETS.items():
        row = {}
        for stat, target in zip(("t", "mean", "sem"), refs):
            if target is None:
                continue
            delta = estimates[term][stat] - target
            tolerance = 0.05 if stat == "t" else 0.005
            row[stat] = dict(
                published=target, delta=delta, within=bool(abs(delta) <= tolerance)
            )
        rows[term] = row
    return rows


def analyze(path):
    totals = Counter()
    params = {"main": [], "separate": [], "fixed": []}
    for d in records(path):
        x, sep, y, counts = design(d)
        fixed, _, fy, fc = design(d, fixed=True)
        require(counts == fc and np.array_equal(y, fy), "Different sensitivity sample")
        totals.update(counts)
        for label, mat in zip(params, (x, sep, fixed)):
            params[label].append(fit(mat, y))
    hits = {}
    for label, a in params.items():
        a = np.array(a)
        hits[label] = dict(
            kappa=int(((a[:, 0] <= 0.000101) | (a[:, 0] >= 99.999999)).sum()),
            coefficients=int((abs(a[:, 1:]) >= 4.999999).sum()),
        )
        params[label] = a
    est = {key: summarize(v) for key, v in zip(TERMS, params["main"][:, 1:].T)}
    for key, col in [("oddball", 5), ("changepoint", 6)]:
        est[key] = summarize(params["separate"][:, col])
    return dict(
        counts=dict(totals),
        bounds=hits,
        estimates=est,
        comparison=compare(est),
        fixed_interaction=summarize(params["fixed"][:, 6]),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", type=Path, default=ROOT / "setup-local" / ZIP)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    results = analyze(args.archive)
    args.out.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
