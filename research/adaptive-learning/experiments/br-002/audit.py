"""Independent BR-002 sensitivity calculation. Read the frozen ZIP, emit aggregate JSON."""

import argparse
import platform
import time
import scipy
from scipy.stats import binomtest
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


def participants(blob, digest):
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
            match = re.fullmatch(r"[^/]+/[A-Z]+_[BG]_(\d+)\.mat", name)
            if match:
                key = match[1]
                require(key not in roster, "Repeated participant")
                roster[key] = name
        require(len(roster) == 39, "Unexpected cohort")
        require(len(set(map(int, roster))) == 39, "Duplicate numeric ID")
        for key, name in sorted(roster.items(), key=lambda item: item[1]):
            digest.update((name + "\n").encode("utf-8"))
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
    odd = moderators[:, 0, 0] == 0
    require(odd.sum() == 4 and not post[~odd].any(), "Context mapping")
    separate = x.copy()
    separate[..., 4] *= odd[:, None]
    separate[..., 5] = x[..., 4] * (~odd[:, None])
    counts["participants"] += 1
    counts["rows"] += errors.size
    counts["block_ends"] += errors.size - updates.size
    counts["nonfinite"] += int((~valid).sum())
    counts["after_oddball"] += int((valid & ~keep).sum())
    return (x, separate), updates, odd, keep, valid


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
    counts["coefficient_bound_hits"] += int((abs(beta) >= 5 - 1e-6).sum())
    counts["concentration_bound_hits"] += int(min(kappa-low, high-kappa) <= 1e-6)
    counts["concentration_upper_bound_hits"] += int(high-kappa <= 1e-6)
    hessian = x.T @ (np.cos(x @ beta - y)[:, None] * x)
    counts["positive_definite_beta_hessian"] += int(
        np.linalg.eigvalsh(hessian).min() > 0
    )
    gradient = objective(beta)[1]
    projected = np.max(abs(beta - np.clip(beta - gradient, -5, 5)))
    require(np.isfinite(projected), "Invalid gradient")
    counts["max_projected_gradient"] = max(counts["max_projected_gradient"], float(projected))
    return beta, 1 - np.cos(x @ beta - y)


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
        "p": 2 * stdtr(n - 1, -abs(t)),
        "ci95": [avg - half, avg + half],
    }



# Supplied BR-001 results.json, estimates.interaction
BASELINE = {'mean': 0.7147661606881829, 'sem': 0.07158693191934462, 't': 9.984589945738893}


def totals(data, masks):
    n = sum(int(m.sum()) for m in masks)
    odd = sum(int(m[d[2]].sum()) for d, m in zip(data, masks, strict=True))
    return dict(retained=n, oddball=odd, changepoint=n-odd)


def arm(data, masks, diagnostics):
    estimates = []
    loss = {name: [] for name in diagnostics}
    restored, other = [], []
    for (designs, y, odd, a, b), mask in zip(data, masks, strict=True):
        require(time.process_time() < 1800, "CPU budget")
        coefficients = []
        for name, x in zip(("primary", "separate"), designs, strict=True):
            beta, residual = fit(x[mask], y[mask], diagnostics[name])
            coefficients.append(beta)
            loss[name].append(residual)
            if name == "primary":
                is_odd = np.broadcast_to(odd[:, None], mask.shape)
                restored.append(residual[(is_odd & ~a)[mask]])
                other.append(residual[(is_odd & a)[mask]])
        main, split = coefficients
        estimates.append((float(main[5]), float(split[4]), float(split[5])))
    interaction, oddball, changepoint = zip(*estimates)
    result = dict(interaction=summarize(interaction), oddball=summarize(oddball),
                  changepoint=summarize(changepoint),
                  dispersion={k: float(np.concatenate(v).mean()) for k, v in loss.items()})
    if all(m is d[4] for m, d in zip(masks, data)):
        result["dispersion"].update(restored_oddball=float(np.concatenate(restored).mean()),
                                    other_oddball=float(np.concatenate(other).mean()))
    json.dumps(result, allow_nan=False)
    return result, np.array(interaction)


def control(data, index, digest):
    rng = np.random.Generator(np.random.PCG64(20261227 + index))
    masks = []
    for _, _, odd, a, b in data:
        mask = b.copy()
        for j in np.flatnonzero(odd):
            k = int((b[j] & ~a[j]).sum())
            mask[j, rng.choice(59, size=k, replace=False)] = False
            digest.update((~mask[j]).astype(np.uint8).tobytes())
        require(np.array_equal(mask[~odd], b[~odd]) and
                np.array_equal(mask.sum(axis=1), a.sum(axis=1)), "Control counts")
        masks.append(mask)
    return masks


def paired(a, b):
    delta = a - b
    result = summarize(delta.tolist())
    avg = result["mean"]
    loo = (delta.sum() - delta) / 38
    lo, hi = result["ci95"]
    decision = ("material inflation" if lo > .07 else
                "material attenuation" if hi < -.07 else
                "practical stability" if lo > -.07 and hi < .07 else "inconclusive")
    result.update(median=float(np.median(delta)), dz=avg/result["sd"],
                  percent_of_B=100*avg/b.mean() if b.mean() else None,
                  positive=int((delta > 0).sum()), zero=int((delta == 0).sum()),
                  negative=int((delta < 0).sum()),
                  sign_agreement=int((np.sign(a) == np.sign(b)).sum()),
                  loo_range=[loo.min(), loo.max()], loo_max_change=abs(loo-avg).max(),
                  decision=decision)
    json.dumps(result, allow_nan=False)
    return result


def calculate(blob):
    require((platform.python_version(), np.__version__, scipy.__version__) ==
            ("3.11.9", "1.26.4", "1.14.0"), "Runtime pins")
    pairing, digest = hashlib.sha256(), hashlib.sha256()
    tally = Counter()
    data = [design(pair, h, tally) for h, pair in participants(blob, pairing)]
    expected = dict(participants=39, rows=18720, block_ends=312, nonfinite=0,
                    after_oddball=1319)
    counts = {k: tally[k] for k in expected}
    require(counts == expected, "Sequential counts")
    ma, mb = [d[3] for d in data], [d[4] for d in data]
    counts.update(A=totals(data, ma), B=totals(data, mb))
    require(counts["A"] == dict(retained=17089, oddball=7885, changepoint=9204)
            and counts["B"] == dict(retained=18408, oddball=9204, changepoint=9204),
            "Arm totals")
    diagnostics = {key: dict(primary=Counter(), separate=Counter()) for key in "ABC"}
    A, a = arm(data, ma, diagnostics["A"])
    gaps = {k: abs(A["interaction"][k]-v) for k, v in BASELINE.items()}
    require(all(v <= (.001 if k == "t" else .00001) for k, v in gaps.items()),
            "Baseline mismatch")
    B, b = arm(data, mb, diagnostics["B"])
    delta = paired(a, b)
    differences, summaries = [], []
    for m in range(100):
        masks = control(data, m, digest)
        require(totals(data, masks) == counts["A"], "Control totals")
        summary, c = arm(data, masks, diagnostics["C"])
        summaries.append(summary)
        differences.append(float(np.mean(c-b)))
        require(np.isfinite(differences[-1]), "Invalid difference")
    for key, models in diagnostics.items():
        require(all(model["fits"] == (3900 if key == "C" else 39)
                    for model in models.values()), "Incomplete fits")
    require(len(differences) == 100, "Incomplete controls")
    extreme = sum(abs(d) >= abs(delta["mean"]) for d in differences)
    interval = binomtest(extreme, 100).proportion_ci(.95, method="exact")
    controls = dict(mean_differences=differences, mean=mean(differences),
                    sd=stdev(differences), mcse=stdev(differences)/10,
                    quantiles=np.quantile(differences, [.025, .5, .975], method="linear").tolist(),
                    extreme_fraction=extreme/100, exact_ci95=list(interval),
                    arm_summaries=summaries)
    require(time.process_time() < 1800, "CPU budget")
    return dict(counts=counts, pairing_sha256=pairing.hexdigest(), masks_sha256=digest.hexdigest(),
                A=A, B=B, paired=delta, controls=controls, fits=diagnostics,
                baseline_absolute_errors=gaps, archive_sha256=DIGEST)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = calculate(args.archive.read_bytes())
        payload = json.dumps(result, indent=2, sort_keys=True, allow_nan=False)
        args.output.write_text(payload + "\n", encoding="utf-8")
    except Exception as error:
        message = str(error) if type(error) in (ValueError, RuntimeError) else type(error).__name__
        raise SystemExit("Stopped at line %d (%s)" % (
            __import__("traceback").extract_tb(error.__traceback__)[-1].lineno,
            message if message.isascii() and re.fullmatch(r"[A-Za-z ]+", message) else type(error).__name__
        )) from None
