"""Same-author cross-check by integer search on inequalities, no planner imports."""
from decimal import Decimal as D, getcontext
from pathlib import Path
import json

getcontext().prec = 45
ROOT = Path(__file__).resolve().parent
C = (D(20).ln()/2).sqrt()


def first(test):
    low, high = 0, 1
    while not test(high):
        low, high = high, high*2
    while high-low > 1:
        mid = (low+high)//2
        if test(mid):
            high = mid
        else:
            low = mid
    return high


def audit(version):
    folder = ROOT.parent/version
    source = json.loads((folder/"scenarios.json").read_text(), parse_float=D)
    outputs = json.loads((folder/"costs.json").read_text(), parse_float=D)
    assert outputs.keys() == source["variants"].keys()
    for name, patch in source["variants"].items():
        x = dict(source["base"], **patch)
        y = outputs[name]
        if name in ("none", "unknown", "unbounded", "lost", "bad"):
            assert "stop" in y
            continue
        p, m, u = x["p"], x["m"], x["u"]
        r = (1+(m-1)*x["rho"])/D(m)
        extra = x.get("other", D(0))
        level = x["L"]
        severe = x.get("destructive", D(0))
        tests = {"G": (2, x["G"], x["dx"], x["g"]),
                 "H": (2, -x["H"], x["do"], -x["h"]),
                 "J": (2, x["G"]-extra, x["dx"]+extra, x["g"]),
                 "L": (1, level, level, D(".9"))}
        if version == "v2":
            tests.update(W=(1, -extra, extra, D("-.02")),
                         V=(1, -severe, severe, D("-.01")))
        failure = (1-x["power"])/len(tests)
        for k, (w, mu, second, threshold) in tests.items():
            def enough(n):
                radius = w*(C/D(n).sqrt()+u)
                gap = mu-threshold-radius
                var = r*(second-mu*mu)/n
                return (radius < x["e"] and gap > 0 and
                        var < failure*(var+gap*gap))
            assert first(enough) == y["needs"][k], (name, k)
        n = max(y["needs"].values())
        assert n == y["eligible"]
        f = first(lambda count: p*count-C*D(count).sqrt() > n)
        assert f == y["starts"]
        assert abs(2*C/D(n).sqrt()-y["radius"]) < D("1e-15")
        for panel, arms, types, forced, command in (("minimum", 3, 2, 0, 0),
                                                     ("extended", 6, 5, 4, 1)):
            probes = (arms*types+forced)*n*m
            jobs = (7+command)*f+probes
            copies = jobs-5*f
            assert y[panel] == dict(histories=f, jobs=jobs, copies=copies, probes=probes,
                                    early=2*f, directive=command*f, input=jobs*4000,
                                    output=jobs*800, hours=(60*f+15*copies)/D(60), retries=0)
    print(version, len(outputs), "scenarios checked")


if __name__ == "__main__":
    audit("v1")
    audit("v2")
