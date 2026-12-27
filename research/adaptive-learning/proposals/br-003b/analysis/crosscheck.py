"""Second calculation by conditioning on the benefit sign count. No executor imports."""
import csv
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
from scipy.special import bdtr, ndtr
from scipy.stats import binom, chi2, t
from scipy.integrate import quad

root = Path(__file__).resolve().parents[1]
spec = json.loads((root/'analysis/design.json').read_text())
start = time.process_time()


def threshold(n, center, sd, boundary):
    # log10 wealth by support point. First number of high coordinates passing.
    def l(x):
        return math.log10((1 + .05*boundary + .95*x)/(1+boundary))
    a, b = l(center-sd), l(center+sd)
    return max(0, math.floor((math.log10(40)-n*a)/(b-a))+1)


def conditional(n, b, h, rho, mean=.03, risk=.005):
    cut = threshold(n, mean, b, .01)
    max_bad = n-threshold(n,0,h,-.01)
    # With k positive benefit signs, each guard count is the sum of two
    # independent binomials. Conditional on k all three pass independently.
    ka = np.arange(n+1)
    prob_k = binom.pmf(ka,n,.5)
    worth = (ka>=cut)&(prob_k>1e-17)
    k = ka[worth,None]
    p = (1+rho)/2
    a = np.arange(max(0,int(np.min(k)*p-12*math.sqrt(n))),
                  min(n,int(np.max(k)*p+12*math.sqrt(n)))+1)[None,:]
    valid = np.minimum(n-k, np.maximum(0,max_bad-a))
    f = np.where(max_bad<a,0.,bdtr(valid.astype(int),n-k,1-p))
    g = (binom.pmf(a,k,p)*f).sum(axis=1)
    limit = int(binom.ppf(.025,n,.02))-1
    return (prob_k[worth] @ g**3) * binom.cdf(limit,n,risk) * (1-.25**n)


def ledger(n):
    paths = [list(range(1,27)),list(range(19,27)),list(range(18,27))]
    usd, requests, inputs, outputs = 0,0,0,0
    for path in paths:
        for j in path:
            for rounds in [1,2]:
                for idx in range(rounds):
                    tokens = 600+(j-1)*8+idx*200
                    inputs += tokens
                    outputs += 40
                    usd += (tokens*.75+40*4.50)/1e6
                    requests += 1
    # Equal mixture x two arms.
    return [x*n*1.02 for x in (requests,inputs,outputs,usd)]


def read(name):
    with (root/'tables'/f'{name}.csv').open() as f:
        return list(csv.DictReader(f))


def verify():
    data = {(r['scenario'],int(r['n'])):r for r in read('mc')}
    output = []
    for key,n in [('low',768),('central',816),('central',1152),('central',1408),
                  ('central',1920),('positive_corr',1408),('high',5632),('high',7168),
                  ('benefit_edge',1408),('tail_edge',1408)]:
        mu,_,b,h,rho,q,*_ = spec['scenarios'][key]
        val = conditional(n,b,h,rho,mu,q)
        r = data[key,n]
        error = abs(float(r['joint'])-val)
        assert error < 5*float(r['se'])+.0002, (key,n,error)
        output.append([key,n,round(val,8),round(error,8)])
    for n in [1408,1920]:
        exact = binom.sf(threshold(n,0,.1,-.01)-1,n,.5)
        error = abs(exact-float(data['null',n]['exclude']))
        assert error < .015
        output.append(['exclude',n,round(exact,8),round(error,8)])
    # Additional independent raw-sign MC at one central point.
    rng = np.random.default_rng(27122026)
    k = rng.binomial(1408,.5,20000)
    ok = k >= threshold(1408,.03,.1,.01)
    for _ in range(3):
        q = rng.binomial(k,.3)+rng.binomial(1408-k,.7)
        ok &= q <= 1408-threshold(1408,0,.08,-.01)
    ok &= (rng.binomial(1408,.005,20000)<binom.ppf(.025,1408,.02))
    ok &= rng.binomial(1408,.75,20000)>0
    assert abs(ok.mean()-output[3][2]) < .012
    for row in read('benchmarks'):
        for n in [int(row['t_n'])-1,int(row['t_n'])]:
            v=n-1
            critical=t.isf(.025,v)
            d=float(row['gap_sd'])
            integral=quad(lambda x: chi2.pdf(x,v)*ndtr(d*math.sqrt(n)-critical*math.sqrt(x/v)),
                          max(0,v-14*math.sqrt(2*v)), v+30*math.sqrt(2*v))[0]
            assert (integral >= float(row['power'])) == (n==int(row['t_n']))
    for row in read('costs'):
        if row['model']=='mini' and row['usage']=='base' and row['package']!='expanded':
            assert np.allclose(ledger(int(row['n'])*int(row['repeats'])),
                               [float(row[k]) for k in ['requests','input','output','usd']],
                               rtol=1e-10)
    assert time.process_time()-start < 420
    return dict(conditioned=['scenario','families','probability','absolute_mc_difference'],
                results=output,second_mc=float(ok.mean()),runs=20000,
                second_se=round(math.sqrt(ok.mean()*(1-ok.mean())/20000),8),
                arithmetic='t sample boundaries and mini base core ledger agree')


if __name__ == '__main__':
    path = root/'tables/crosscheck.json'
    content = json.dumps(verify(),indent=2)+'\n'
    if '--check' in sys.argv:
        assert path.read_text()==content
    else:
        path.write_text(content)
    print(content)
