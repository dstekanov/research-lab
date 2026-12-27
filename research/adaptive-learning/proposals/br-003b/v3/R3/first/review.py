"""Ex ante I/P Brier calculations. Python 3.11, NumPy. No samples, files or APIs as input.
Run with python3.11 -B output/review.py NEW_DIRECTORY. Existing outputs are never edited.
"""
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
from sys import argv
import csv
import numpy as np

R = F(3, 5), F(19, 20)
RB = F(17, 20)
HALF = F(1, 2)
A = tuple(range(1, 17, 2)) + (17, 18, 19, 21, 23, 25)
B = tuple(range(2, 17, 2)) + (20, 22, 24, 26)
assert sorted(A+B) == list(range(1, 27))
Q = tuple(r*r+(1-r)**2 for r in R)
QBAR = sum(Q)*HALF


def v(p):
    return p*(1-p)


def ones(r, h):
    return r if h else 1-r


def binom(n, j, p):
    return comb(n, j)*p**j*(1-p)**(n-j)


def risk(cells):
    assert sum(p for p, _ in cells) == 1
    return sum(p*v(z/p) for p, z in cells if p)


def exact(t, s):
    """Integrate out symbol-independent observations. Cells are (mass, mass times p)."""
    seq = A if t in A else B
    indices = [i for i in seq if t-s <= i < t]
    cells = []
    if t in B or t <= 17:
        n = len(indices)
        rs = (RB,) if t in B else R
        for j in range(n+1):
            p = z = F(0)
            for r, h in product(rs, (0, 1)):
                u = ones(r, h)
                weight = binom(n, j, u)/(2*len(rs))
                p += weight
                z += weight*((1-h) if t == 17 else u)
            cells.append((p, z))
        return risk(cells)
    # If any old A is retained then 17 is present, revealing H. Integrate H by symmetry.
    n = sum(i < 17 for i in indices)
    m = sum(i >= 18 for i in indices)
    assert not n or 17 in indices
    for k, j in product(range(n+1), range(m+1)):
        p = z = F(0)
        for r, c in product(R, (0, 1)):
            u = ones(r, c)
            weight = binom(n, k, r)*binom(m, j, u)/4
            p += weight
            z += weight*u
        cells.append((p, z))
    return risk(cells)


def threshold(b):
    return HALF if b == 0 else F(int(b > 0))


def primary():
    """Separate 19 calculation. Orient H=1, X17=0 by bit symmetry for these rules."""
    kcells = []
    for k in range(9):
        lo, hi = [binom(8, k, r)*HALF for r in R]
        w = hi/(lo+hi)
        kcells.append((k, lo+hi, w, (1-w)*Q[0]+w*Q[1]))
    assert sum(p for k, p, w, q in kcells) == 1
    assert sum(p*q for k, p, w, q in kcells) == QBAR

    def pooled(test):
        return (sum(p*q for k, p, w, q in kcells if test(k)) /
                sum(p for k, p, w, q in kcells if test(k)))

    def repeat(b, prob):
        return prob if b else 1-prob

    losses = {}
    for k, p, w, q in kcells:
        compressed = pooled(lambda j: (j >= 7) == (k >= 7))
        imbalance = pooled(lambda j: abs(2*j-8) == abs(2*k-8))
        for b in (0, 1):
            target = repeat(b, q)
            preds = {
                "fair": HALF,
                "copy_17": F(0),
                "copy_18": F(b),
                "mean_17_18": F(b, 2),
                "old_majority_tie_half": threshold(2*k-8),
                "all_A_majority_tie_half": threshold(2*(k+b)-10),
                "all_A_mean": F(k+b, 10),
                "repeat_18_at_mean_r": repeat(b, sum(R)/2),
                "repeat_18_pooled": repeat(b, QBAR),
                "repeat_18_MAP_r": repeat(b, Q[int(w > HALF)]),
                "repeat_18_one_bit": repeat(b, compressed),
                "repeat_18_abs_imbalance": repeat(b, imbalance),
                "full": target,
            }
            for name, pred in preds.items():
                losses[name] = losses.get(name, F(0))+p*HALF*(v(target)+(target-pred)**2)
    losses["oracle_r"] = sum(map(v, Q))/2
    assert losses["full"] == exact(19, 18)
    assert losses["repeat_18_pooled"] == exact(19, 1) == v(QBAR)
    assert losses["copy_18"] == 1-QBAR
    assert losses["full"]-losses["oracle_r"] == sum(p*w*(1-w)*(Q[1]-Q[0])**2 for k,p,w,q in kcells)
    assert losses["repeat_18_pooled"]-losses["full"] == sum(p*(q-QBAR)**2 for k,p,w,q in kcells)
    return kcells, losses


def paths(seq):
    """Directly sum over literal symbol-specific strings and H, r, I/P in floating point.
    Independent implementation uses no binomial grouping and no C independence shortcut.
    """
    size = 1 << len(seq)
    bits = ((np.arange(size)[:, None] >> np.arange(len(seq))) & 1)
    states = {}
    post = np.array(seq) >= 18
    for h in (0, 1):
        if seq == B:
            states[h, 0.85, 0] = np.where(bits == h, .85, .15).prod(axis=1)/2
        else:
            for r, flip in product((.60, .95), (0, 1)):
                probs = np.where(bits == (h ^ (post & flip)), r, 1-r)
                probs[:, seq.index(17)] = bits[:, seq.index(17)] != h
                states[h, r, flip] = probs.prod(axis=1)/8
    weights = sum(states.values())
    assert abs(weights.sum()-1) < 1e-13
    return bits, weights, states


def direct_rules(bits, weights, states):
    """Fit conditional repeat frequencies by grouping strings, score actual squared errors."""
    h = 1-bits[:, A.index(17)]
    b = bits[:, A.index(18)]
    y = bits[:, A.index(19)]
    cnt = bits[:, :8].sum(axis=1)
    matches = np.where(h, cnt, 8-cnt)
    old = np.sign(cnt-4)*.5+.5
    maj = np.sign(bits[:, :10].sum(axis=1)-5)*.5+.5
    repeat = b == y
    def freq(key):
        key = key.astype(int)
        den = np.bincount(key, weights)
        nums = np.bincount(key, weights*repeat)
        return nums[key]/den[key]
    def pred(q):
        return np.where(b, q, 1-q)
    hi = np.bincount(matches, sum(w for (_,r,_),w in states.items() if r == .95))
    mi = hi/np.bincount(matches, weights)
    p = {
        "fair": .5,
        "copy_17": 1-h,
        "copy_18": b,
        "mean_17_18": (1-h+b)/2,
        "old_majority_tie_half": old,
        "all_A_majority_tie_half": maj,
        "all_A_mean": bits[:, :10].mean(axis=1),
        "repeat_18_at_mean_r": pred(.775),
        "repeat_18_pooled": pred(np.sum(weights*repeat)),
        "repeat_18_MAP_r": pred(np.where(mi[matches] > .5, .905, .52)),
        "repeat_18_one_bit": pred(freq(matches >= 7)),
        "repeat_18_abs_imbalance": pred(freq(abs(cnt-4))),
        "full": pred(freq(matches)),
    }
    losses = {name: np.sum(weights*(y-prob)**2) for name, prob in p.items()}
    losses["oracle_r"] = sum(np.sum(w*(y-pred(.905 if r==.95 else .52))**2)
                             for (_, r, _), w in states.items())
    return losses


def direct():
    results = {}
    for seq in (A, B):
        bits, weights, states = paths(seq)
        if seq == A:
            rules = direct_rules(bits, weights, states)
        for i, t in enumerate(seq):
            y = bits[:, i]
            for s in range(t):
                first = next(j for j, u in enumerate(seq) if u >= t-s)
                codes = (np.arange(len(weights)) >> first) % (1 << (i-first))
                masses = np.bincount(codes, weights)
                forecasts = np.bincount(codes, weights*y)/masses
                results[t,s] = np.sum(weights*(y-forecasts[codes])**2)
    return results, rules


def table(folder, name, keys, rows):
    with (folder / name).open("x", newline="", encoding="utf-8") as target:
        out = csv.writer(target, lineterminator="\n")
        out.writerow(keys.split())
        out.writerows(rows)


def paired(value, other):
    err = abs(float(value)-other)
    assert err < 1e-11, (value, other, err)
    return [str(value), f"{float(value):.14f}", f"{other:.14f}", f"{err:.3e}"]


def run(folder):
    folder.mkdir(parents=False, exist_ok=True)
    kcells, rules = primary()
    losses = {(t,s): exact(t,s) for t in range(1,27) for s in range(t)}
    checks, rulechecks = direct()
    assert checks.keys() == losses.keys() and rulechecks.keys() == rules.keys()
    suffixes = []
    for (t,s), value in losses.items():
        if s:
            assert value <= losses[t,s-1]
        seq = A if t in A else B
        ns = sum(t-s <= i < t for i in seq)
        suffixes.append([t, "A" if t in A else "B", s, ns, *paired(value, checks[t,s]),
                         f"{float(value-losses[t,t-1]):.14f}"])
    rule_rows = [[name, *paired(value,rulechecks[name]), f"{float(value-rules['full']):.14f}"]
                 for name,value in rules.items()]
    table(folder, "suffix.csv", "row case last_rows same_case exact_brier brier direct abs_diff excess_over_full", suffixes)
    table(folder, "rules19.csv", "rule exact_brier brier direct abs_diff excess_over_full", rule_rows)
    table(folder, "posterior19.csv", "matches mass high_posterior repeat_probability mass_dec high_dec repeat_dec",
          [[k,p,w,q,*[f"{float(x):.14f}" for x in (p,w,q)]] for k,p,w,q in kcells])
    print("Maximum discrepancies", max(abs(float(v)-checks[i]) for i,v in losses.items()),
          max(abs(float(v)-rulechecks[i]) for i,v in rules.items()))


if __name__ == "__main__":
    run(Path(argv[1]))
