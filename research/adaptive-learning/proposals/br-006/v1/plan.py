"""Sufficient planning bounds. No samples or simulated responses."""
import json
from math import floor, isfinite, log, sqrt
from pathlib import Path


def require(ok):
    if not ok:
        raise ValueError("Invalid probability, pair, or design input")


def pair(d, a, first=None):
    require(0 <= d <= 1 and abs(a) <= d)
    pos, neg = (d+a)/2, (d-a)/2
    both = (1-d)/2 if first is None else first-pos
    require(-1e-14 <= both <= 1-d+1e-14)
    return pos, neg, max(0, both), max(0, 1-d-both)


def starts(n, p):
    if p == 1:
        return n
    c = sqrt(log(20)/2)
    return floor(((c+sqrt(c*c+4*p*n))/(2*p))**2)+1


def budget(f, n, m, extended):
    early, directed = 2*f, int(extended)*f
    probes = n*m*(34 if extended else 6)
    copies = early+directed+probes
    return dict(histories=f, early=early, directive=directed, probes=probes,
                copies=copies, jobs=5*f+copies, input=20000*f+4000*copies,
                output=4000*f+800*copies, hours=f+copies/4, retries=0)


def design(p, G, dx, H, do, L, rho, m, u, g, h, e, power):
    if None in locals().values():
        return {"stop": "unknown input"}
    require(all(isfinite(v) for v in locals().values()))
    require(all(0 <= v <= 1 for v in (p, L, rho, u, g, h, e)))
    require(type(m) is int and m >= 1 and 0 < power < 1 and e > 0)
    pair(dx, G)
    pair(do, H, 1-L)
    if p == 0:
        return {"stop": "no eligible families"}
    b = (1-power)/4
    c = sqrt(log(20)/2)
    factor = rho+(1-rho)/m
    need = {}
    for key, gap, w, var in (("G", G-g, 2, dx-G*G), ("H", h-H, 2, do-H*H),
                             ("J", G-g, 2, dx-G*G), ("L", L-.90, 1, L*(1-L))):
        if min(gap, e) <= w*u:
            return {"stop": "insufficient slack "+key}
        power_n = ((w*c+sqrt(var*factor*(1-b)/b))/(gap-w*u))**2
        precision_n = (w*c/(e-w*u))**2
        need[key] = floor(max(power_n, precision_n))+1
    n = max(need.values())
    f = starts(n, p)
    return dict(needs=need, eligible=n, starts=f, radius=2*c/sqrt(n),
                minimum=budget(f, n, m, False), extended=budget(f, n, m, True))


def scenarios():
    s = json.loads(Path(__file__).with_name("scenarios.json").read_text())
    return {name: design(**{**s["base"], **changes}) for name, changes in s["variants"].items()}


if __name__ == "__main__":
    print(json.dumps(scenarios(), indent=2))
