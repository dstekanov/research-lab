"""Independent BR-001 primary calculation. Read the frozen ZIP, emit aggregate JSON."""

import argparse
from collections import Counter
import hashlib
from io import BytesIO
import json
from math import log, pi, sqrt
from pathlib import Path
import re
from statistics import mean, stdev
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat
from scipy.optimize import brentq, minimize
from scipy.special import expit, i0e, i1e, stdtr, stdtrit


DIGEST = "62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6"
MD5 = "235fad11706c1b93c7a12b55fcde5757"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def participants(blob):
    """Validate cohort and pair each file's two task records without extracting files."""
    require(
        len(blob) == 1337958
        and hashlib.sha256(blob).hexdigest() == DIGEST
        and hashlib.md5(blob).hexdigest() == MD5,
        "Archive changed",
    )
    with ZipFile(BytesIO(blob)) as archive:
        require(archive.testzip() is None, "Bad ZIP member")
        roster = {}
        for name in archive.namelist():
            match = re.fullmatch(r"cannonBehavData_forDryad/ADL_[BG]_(\d+)\.mat", name)
            if match:
                key = match[1]
                require(key not in roster, "Repeated participant")
                roster[key] = name
        require(len(roster) == 39, "Unexpected cohort")
        for key, name in roster.items():
            records = loadmat(BytesIO(archive.read(name)), simplify_cells=True)
            cp = records["DataCP_" + key]
            odd = records["DataOddball_" + key]
            order = np.unique(np.r_[cp["cBal"], odd["cBal"]]).tolist()
            require(order in ([1], [2]), "Unexpected counterbalance")
            require(
                np.all(cp["cond"] == "main") and np.all(odd["cond"] == "oddball"),
                "Unexpected context",
            )
            # The other context's flag is entirely NaN, so each mean uses 240 trials.
            require(
                np.isnan(cp["oddBall"]).all() and np.isnan(odd["cp"]).all(),
                "Unexpected event coding",
            )
            hazard = (np.nanmean(cp["cp"]) + np.nanmean(odd["oddBall"])) / 2
            require(0 < hazard < 1, "Invalid hazard")
            yield hazard, (odd, cp) if order == [1] else (cp, odd)


def signed_angles(x, y, name, counts):
    """Arguments are in degrees. Measure antipodal proximity without changing signs."""
    a = np.exp(1j * np.deg2rad(x))
    b = np.exp(1j * np.deg2rad(y))
    angle = np.angle(a / b)
    gap = abs(abs(x - y) - 180)
    counts[name + "_exact_180"] += int(np.sum(gap == 0))
    counts[name + "_near_180_positive"] += int(np.sum((gap <= 1e-11) & (angle > 0)))
    counts[name + "_near_180_negative"] += int(np.sum((gap <= 1e-11) & (angle < 0)))
    return angle


def predict(error, hazard, variance, drift_precision, cp):
    """Run four independent blocks together, tracking uncertainty in run-length units."""
    uncertainty = np.empty_like(error)
    surprise = np.empty_like(error)
    run = np.full(4, (1 - 0.99) / 0.99)
    log_odds = log(hazard / (1 - hazard)) - 0.5 * log(2 * pi)
    for j in range(60):
        r = 1 / (1 + run)
        v = variance[:, j]
        e = error[:, j]
        predictive = v / (1 - r)
        s = expit(log_odds + 0.5 * (np.log(predictive) + e**2 / predictive))
        uncertainty[:, j] = r
        surprise[:, j] = s
        if j == 59:
            break
        # Mixture variance = average within-component variance + between-mean variance.
        if cp:
            event_variance, separation, drift = v, e * (1 - r), 0
        else:
            event_variance, separation = v / run, e * r
            drift = 1 / drift_precision[:, j + 1]
        posterior = s * event_variance + (1 - s) * (v * r)
        posterior += s * (1 - s) * separation**2 + drift
        run = v / posterior
    require(
        np.isfinite(uncertainty).all() and np.isfinite(surprise).all(),
        "Nonfinite model estimates",
    )
    return uncertainty, surprise


def condition(record, hazard, counts):
    def blocks(key):
        values = np.asarray(record[key], dtype=float)
        require(values.shape == (240,), "Unexpected trial count")
        return values.reshape(4, 60)

    block_id = blocks("block")
    require(
        np.all(block_id == block_id[:, :1]) and np.unique(block_id).size == 4,
        "Expected four contiguous 60-trial blocks per context",
    )
    cp = record["cond"][0] == "main"
    shield = blocks("pred")
    outcome = blocks("outcome")
    counts["outcomes_360"] += int(np.sum(outcome == 360))
    error = signed_angles(np.where(outcome == 360, 0, outcome), shield, "error", counts)
    step = signed_angles(shield[:, 1:], shield[:, :-1], "update", counts)
    r, s = predict(error, hazard, 1 / blocks("sigma"), blocks("driftConc"), cp)
    moderators = np.stack([np.full_like(r, float(cp)), r, s, blocks("hit")], axis=-1)
    post = np.zeros_like(error, dtype=bool)
    post[:, 1:] = blocks("oddBall")[:, :-1] == 1
    counts["oddball_flags"] += int(np.sum(blocks("oddBall") == 1))
    counts["terminal_oddball_flags"] += int(np.sum(blocks("oddBall")[:, -1] == 1))
    return error, moderators, step, post, np.diff(shield, axis=1)


def design(pair, hazard, counts):
    require(pair[0]["block"][-1] != pair[1]["block"][0], "Merged context boundary")
    arrays = (condition(record, hazard, counts) for record in pair)
    errors, moderators, updates, post, degrees = (
        np.vstack(parts) for parts in zip(*arrays)
    )
    # Center on all 480 trials before constructing the 8 x 59 possible transitions.
    centered = moderators - np.nanmean(moderators, axis=(0, 1))
    c, r, s, hit = np.moveaxis(centered[:, :-1], -1, 0)
    e = errors[:, :-1]
    x = np.stack([np.ones_like(e), e, e * c, e * r, e * s, e * s * c, e * hit], axis=-1)
    valid = np.isfinite(updates) & np.isfinite(x).all(axis=-1)
    keep = valid & ~post[:, :-1]
    counts["participants"] += 1
    counts["blocks"] += len(errors)
    counts["trials"] += errors.size
    counts["terminal_excluded"] += errors.size - updates.size
    counts["nonfinite_excluded_after_terminal"] += int((~valid).sum())
    counts["post_oddball_excluded_after_finite"] += int((valid & ~keep).sum())
    counts["post_oddball_also_terminal"] += int(post[:, -1].sum())
    counts["retained"] += int(keep.sum())
    counts["retained_changepoint"] += int((keep & (c > 0)).sum())
    counts["retained_oddball"] += int((keep & (c < 0)).sum())
    counts["retained_exact_zero_updates"] += int((keep & (updates == 0)).sum())
    counts["retained_equal_predictions"] += int((keep & (degrees == 0)).sum())
    counts["retained_abs_update_below_half_degree"] += int(
        (keep & (abs(updates) < np.deg2rad(0.5))).sum()
    )
    return x[keep], updates[keep]


def fit(x, y, counts):
    """For every allowed kappa > 0, the same beta minimizes sum(1 - cos(residual))."""

    def objective(beta):
        residual = x @ beta - y
        return 2 * np.sum(np.sin(residual / 2) ** 2), x.T @ np.sin(residual)

    result = minimize(
        objective,
        [0, 1, 0, 0, 0, 0, 0],
        jac=True,
        method="SLSQP",
        bounds=[(-5, 5)] * 7,
        options={"ftol": 1e-12, "maxiter": 500},
    )
    if not result.success:
        raise RuntimeError("Profile fit failed: " + result.message)
    beta = result.x
    require(np.isfinite(beta).all() and np.isfinite(result.fun), "Nonfinite fit")
    # The remaining scalar optimum solves I1(k)/I0(k) = average cosine.
    target = 1 - result.fun / len(y)

    def score(k):
        return i1e(k) / i0e(k) - target

    low, high = 0.0001, 100.0
    if score(low) >= 0:
        kappa = low
    elif score(high) <= 0:
        kappa = high
    else:
        kappa = brentq(score, low, high)
    require(np.isfinite(kappa), "Nonfinite concentration")
    counts["fits"] += 1
    counts["coefficient_bound_hits"] += int((abs(beta) >= 5 - 1e-8).sum())
    counts["concentration_bound_hits"] += int(kappa in (low, high))
    counts["concentration_upper_bound_hits"] += int(kappa == high)
    hessian = x.T @ (np.cos(x @ beta - y)[:, None] * x)
    counts["positive_definite_beta_hessian"] += int(
        np.linalg.eigvalsh(hessian).min() > 0
    )
    gradient = objective(beta)[1]
    projected = np.max(abs(beta - np.clip(beta - gradient, -5, 5)))
    return float(beta[5]), float(projected)


def summarize(coefficients):
    n = len(coefficients)
    avg = mean(coefficients)
    sd = stdev(coefficients)
    sem = sd / sqrt(n)
    t = avg / sem
    half = sem * stdtrit(n - 1, 0.975)
    return {
        "n": n,
        "mean": avg,
        "sd": sd,
        "sem": sem,
        "df": n - 1,
        "t": t,
        "p_two_sided": 2 * stdtr(n - 1, -abs(t)),
        "ci95": [avg - half, avg + half],
    }


def calculate(blob):
    counts = Counter()
    estimates = []
    residuals = []
    for hazard, pair in participants(blob):
        x, y = design(pair, hazard, counts)
        beta, projected = fit(x, y, counts)
        estimates.append(beta)
        residuals.append(projected)
    return {
        "sha256": DIGEST,
        "md5": MD5,
        "counts": dict(counts),
        "primary": summarize(estimates),
        "max_projected_gradient": max(residuals),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    evidence = calculate(args.archive.read_bytes())
    args.output.write_text(
        json.dumps(evidence, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
