"""Six-gate finite sample planning. Read only, no simulation."""
from math import floor, isfinite, log, sqrt
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from v1.plan import budget, pair, require, starts


def design(p, G, dx, H, do, L, rho, m, u, g, h, e, power, other, destructive):
    inputs = tuple(locals().values())
    if None in inputs:
        return {"stop": "unknown input"}
    require(all(type(v) in (int, float) and isfinite(v) for v in inputs))
    require(all(0 <= v <= 1 for v in (p, L, rho, u, g, h, e)))
    require(type(m) is int and m >= 1 and 0 < power < 1 and e > 0)
    _, _, _, correct = pair(dx, G)
    pair(do, H, 1-L)
    require(0 <= other <= correct and 0 <= destructive <= 1-L+1e-14)
    if p == 0:
        return {"stop": "no eligible families"}
    J = G-other
    gates = dict(G=(G-g, 2, dx-G**2), H=(h-H, 2, do-H**2),
                 J=(J-g, 2, dx+other-J**2), L=(L-.90, 1, L*(1-L)),
                 W=(.02-other, 1, other*(1-other)),
                 V=(.01-destructive, 1, destructive*(1-destructive)))
    b = (1-power)/len(gates)
    c = sqrt(log(20)/2)
    factor = rho+(1-rho)/m
    need = {}
    for key, (gap, w, var) in gates.items():
        if min(gap, e) <= w*u:
            return {"stop": "insufficient slack "+key}
        s = sqrt(var*factor*(1-b)/b)
        need[key] = floor(max(((w*c+s)/(gap-w*u))**2, (w*c/(e-w*u))**2))+1
    n = max(need.values())
    f = starts(n, p)
    return dict(needs=need, eligible=n, starts=f, radius=2*c/sqrt(n),
                minimum=budget(f, n, m, False), extended=budget(f, n, m, True))


def scenarios():
    s = json.loads(Path(__file__).with_name("scenarios.json").read_text())
    return {name: design(**{**s["base"], **changes}) for name, changes in s["variants"].items()}


if __name__ == "__main__":
    print(json.dumps(scenarios(), indent=2))
