"""Offline planning only. No task generation or network client."""
import csv
import io
import itertools
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
from scipy.stats import beta, binom, nct, norm, t
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / 'design.json').read_text())
OUT = HERE.parent / 'tables'
START = time.process_time()
R = P['runs']
LOG = math.log(40)


def table(name, rows, check):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: round(float(v), 8) if isinstance(v, (float, np.floating))
                         else v for k, v in row.items()})
    path = OUT / (name + '.csv')
    if check:
        assert path.read_bytes() == buf.getvalue().encode(), name
    else:
        path.write_bytes(buf.getvalue().encode())


def normal_n(gap, sd, power):
    if gap <= 0 or sd < 0:
        return None
    if sd == 0:
        return 1
    return math.ceil(((norm.ppf(.975) + norm.ppf(power)) * sd / gap)**2)


def t_power(n, d):
    return nct.sf(t.ppf(.975, n-1), n-1, d * math.sqrt(n))


def benchmark(check):
    rows, mde = [], []
    for d, power in itertools.product([.1, .2, .3, .5], [.8, .9]):
        n = normal_n(d, 1, power)
        exact = n
        while t_power(exact, d) < power:
            exact += 1
        rows.append(dict(gap_sd=d, power=power, normal_n=n, t_n=exact,
                         power_at_normal_n=t_power(n, d)))
    for n, power, sd in itertools.product(P['grid'], [.8, .9], [.06, .10, .15]):
        d = brentq(lambda x: t_power(n, x) - power, 0, 2)
        mde.append(dict(n=n, power=power, sd=sd, t_gap_sd=d,
                        brier_alternative=P['delta'] + sd*d,
                        expected_t_width=2*t.ppf(.975,n-1)*sd/math.sqrt(n)
                        * math.exp(math.lgamma(n/2)-math.lgamma((n-1)/2))
                        * math.sqrt(2/(n-1)),
                        normal_power_at_gap_02=norm.cdf(.02*math.sqrt(n)/sd-norm.ppf(.975))))
    table('benchmarks', rows, check)
    table('precision', mde, check)


def rows_by_component():
    # Counts of past rows, by unique decision, including the common fork.
    core = list(range(18)) + list(range(18, 26))*2 + list(range(17, 26))
    return {'C': core, 'D': core, 'A': core, 'B': core,
            'H4_remove': [18, 18], 'H4_intact': [18, 18],
            'copy': [18, 18], 'unrelated': [18, 18], 'reverse': [18, 18],
            'empty': [18, 18], 'H5_clear': [], 'H6': [],
            'key_intact': [18, 18], 'key_remove': [18, 18]}


def unit(usage, model, component, cached=0., batch=False):
    fixed, per, turns, extra, output, retry, seconds = P['usage'][usage]
    histories = rows_by_component()[component]
    q = len(histories)
    # E[T(T+1)/2] for mixtures of neighboring integers, not a plug-in mean.
    k = int(turns)
    triangular = (k+1)*(turns-k/2)
    supplement = {'A': 80, 'B': 80, 'copy': 512, 'unrelated': 512,
                  'reverse': 512, 'empty': 512}.get(component, 0)
    if usage == 'cap':
        calls = q * 4  # Up to one technical retry per decision.
        inp = calls * fixed
    else:
        calls = q * (1+turns) * (1+retry)
        inp = ((q*(fixed+supplement) + per*sum(histories))*(1+turns)
               + q*extra*triangular)*(1+retry)
    out = calls * output
    price, hit, bill = P['tariffs'][model]
    assert 0 <= cached <= 1 and not (cached and batch)
    cost = (inp*((1-cached)*price + cached*hit) + out*bill)/1e6
    return np.array([q, sum(histories), q*turns, calls, inp, out,
                     cost*(.5 if batch else 1), calls*seconds])


def package(model, usage, extended=False, repeats=1, **kw):
    names = list(rows_by_component()) if extended else ['C', 'D']
    return sum(unit(usage, model, key, **kw) for key in names)*repeats


def affordable(budget, per):
    return math.floor(budget/per)


def lower_log(values, m):
    return np.log1p(P['bet']*(values-m)/(1+m))


def endpoint(x, counts, side=1):
    # At x=-1 the lower endpoint stays -1.
    vals = side*x
    lo, hi = -1., 1.
    for _ in range(42):
        mid = (lo+hi)/2
        if np.dot(counts, lower_log(vals,mid)) > LOG:
            lo = mid
        else:
            hi = mid
    return side*lo


def cp_upper(k, n):
    return 1. if k == n else beta.ppf(.975, k+1, n-k)


def law(name):
    mu, harm, b, s, rho, p, z, miss = P['scenarios'][name]
    if name in ('nonuse','silent'):
        mu *= (1-z)/.75
    signs = np.array(list(itertools.product([-1.,1.], repeat=4)))
    prob = .5*np.prod((1+rho*signs[:, :1]*signs[:, 1:])/2, axis=1)
    x = signs*[b,s,s,s] + [mu,0,harm,0]
    if name == 'rare_skew':
        x[:,2] = .8*(signs[:,2]>0)
        prob = .5*np.prod((1+rho*signs[:, :1]*signs[:, [1,3]])/2, axis=1)
        prob *= np.where(signs[:,2]>0, .0125, .9875)
    assert np.max(np.abs(2*x[:,0]+x[:,1])) <= 1
    assert np.isclose(prob.sum(), 1)
    return x, prob, p, z, miss


def mc(name, n):
    if time.process_time()-START > P['cpu_seconds']:
        raise TimeoutError((name,n))
    rng = np.random.default_rng([P['seed'], list(P['scenarios']).index(name), n])
    x, prob, risk, silent, miss = law(name)
    true = prob @ x
    freq = rng.multinomial(n, [*(prob*(1-miss)),miss], size=R)
    counts = freq[:,:-1].astype(float)
    missing = freq[:,-1]
    # All comparisons use one draw of joint counts. Negation orients every veto upward.
    y = x * [1,-1,-1,-1]
    m = np.array([P['delta']]+[-P['harm']]*3)
    gate = counts @ lower_log(y,m) + missing[:,None]*math.log(1-P['bet']) > LOG
    against = counts @ lower_log(-y,-m) + missing[:,None]*math.log(1-P['bet'])
    events = rng.binomial(n-missing,risk)
    tail = binom.cdf(events+missing,n,P['tail']) < .025
    usage = rng.binomial(n-missing,1-silent)>0
    advance = gate.all(1) & tail & usage
    unsafe = (against[:,1:] > math.log(160)).any(1) | (binom.sf(events-1,n,P['tail']) < .00625)
    any_read = usage.mean()
    # Coverage of two-sided marginal intervals, envelope under missingness.
    def cover(side):
        return counts @ lower_log(side*x,side*true) + missing[:,None]*math.log(1-P['bet']) <= LOG
    covered = (cover(1)&cover(-1)).mean(0)
    fail_b = against[:,0] > LOG
    p = advance.mean()
    se = math.sqrt(p*(1-p)/R)
    # Actual decision interval mean width. Benefit has only two support points.
    f = counts[:,:8].sum(1)
    def bound(sign):
        a, b = sign*x[0,0],sign*x[-1,0]
        left, right = np.full(R,-1.),np.ones(R)
        for _ in range(42):
            mid = (left+right)/2
            ok = (f*lower_log(a,mid)+(n-missing-f)*lower_log(b,mid)
                  + missing*math.log(1-P['bet']))>LOG
            left = np.where(ok,mid,left)
            right = np.where(ok,right,mid)
        return sign*left
    return dict(scenario=name,n=n,runs=R,joint=p,se=se,screen=p-2*se,
                benefit=gate[:,0].mean(),isolated=gate[:,1].mean(),
                stable=gate[:,2].mean(),outside=gate[:,3].mean(),
                tail=tail.mean(),read=any_read,exclude=fail_b.mean(),
                harm=unsafe.mean(),inconclusive=(~(unsafe|advance|fail_b)).mean(),
                coverage_b=covered[0],coverage_i=covered[1],coverage_s=covered[2],
                coverage_o=covered[3],mean_width=(bound(-1)-bound(1)).mean(),
                mc_max_se=.5/math.sqrt(R))


def costs(chosen, data, check):
    prices, caps, parts = [], [], []
    fields = ['forecasts','past_rows','local_ops','requests','input','output','usd','serial_s']
    for model, usage in itertools.product(P['tariffs'], P['usage']):
        for key in rows_by_component():
            parts.append(dict(model=model,usage=usage,component=key,
                              **dict(zip(fields,unit(usage,model,key)))))
        for pkg, n, r, ext in [('pilot',P['pilot'],2,False),('core80',chosen[.8],1,False),
                                ('core90',chosen[.9],1,False),
                                ('dual90',chosen['dual'],1,False),
                                ('expanded',chosen['dual'],1,True)]:
            if n is None:
                continue
            per = package(model,usage,ext,r)
            vec = per*n
            # Serial within family. Sixteen workers, assumed 4500 RPM / 900k TPM.
            wall = max(math.ceil(n/16)*per[-1],60*vec[3]/4500,60*(vec[4]+vec[5])/900000)
            prices.append(dict(model=model,usage=usage,package=pkg,n=n,repeats=r,
                **dict(zip(fields,vec)),one_family_s=per[-1],hours=wall/3600,
                reserve_usd=vec[-2]*(1 if usage=='cap' else 1.2),
                cache25_usd=package(model,usage,ext,r,cached=.25)[-2]*n,
                batch_usd=vec[-2]/2))
        for budget in P['budgets']:
            per = package(model,usage)
            n = affordable(budget,per[-2]*(1 if usage=='cap' else 1.2))
            row = data.get(('central',n),{})
            caps.append(dict(model=model,usage=usage,usd=budget,n=n,
                             n_two_repeats=n//2,probability=0 if usage=='low' else row.get('joint',0),
                             se=0 if usage=='low' else row.get('se',0),exclude_if_null=data.get(('null',n),{}).get('exclude',0)))
    table('costs',prices,check)
    table('affordable',caps,check)
    table('components',parts,check)



def supplements(targets,chosen,data,check):
    # Expected Brier resolution from history. Sum over sufficient counts, no worlds.
    k = np.arange(9)
    l, h = binom.pmf(k,8,.6), binom.pmf(k,8,.95)
    match = (.52*l+.905*h)/(l+h)
    gain = (match-.7125)**2 * (l+h)/2
    table('headroom',[dict(count=i,mass=(l[i]+h[i])/2,
        conditional_repeat=match[i],gain_contribution=gain[i],
        total_resolution=gain.sum()) for i in range(9)],check)
    output = []
    for row in targets:
        if not row['n']:
            continue
        n = row['n']
        qty = package('mini','base')
        output.append(dict(**row,requests=n*qty[3],input=n*qty[4],output=n*qty[5],
            hours=math.ceil(n/16)*qty[7]/3600,
            null_exclusion=data['null',n]['exclude']))
    table('tradeoffs',output,check)
    sec = []
    for n in sorted(set(chosen.values())):
        for key,sd in [('H4',.12),('H6',.16)]:
            sec.append(dict(n=n,diagnostic=key,sd=sd,half_width=norm.ppf(.975)*sd/math.sqrt(n),
                gap80=(norm.ppf(.975)+norm.ppf(.8))*sd/math.sqrt(n)))
    table('secondary',sec,check)
    table('rare',[dict(n=n,rate=p,expected=n*p,p_none=(1-p)**n,
                       lo=binom.ppf(.025,n,p),hi=binom.ppf(.975,n,p),
                       upper_if_zero=cp_upper(0,n)) for n,p in itertools.product(
                       [P['pilot'],chosen[.9],chosen['dual']],[.001,.005,.01,.05])],check)
    table('repeat',[dict(arm_sd=.12,arm_correlation=c,family_icc=icc,repeats=r,
        sd_diff=math.sqrt(2*.12**2*(1-c)*(icc+(1-icc)/r)),
        effective_n_relative_to_same_cost=1/(1+(r-1)*icc))
        for c,icc,r in itertools.product([.2,.65,.9],[0,.5,.9],[1,2,4])],check)
    table('limits',[dict(scenario=key,benefit=mu,margin=m,harm_limit=g,
          normal_gain_n90=normal_n(mu-m,b,.9),
          normal_guard_n90=normal_n(g-harm,s,.9),
          expected_gain_log=float(law(key)[1] @ lower_log(law(key)[0][:,0],m)),
          expected_guard_log=float(law(key)[1] @ lower_log(-law(key)[0][:,2],-g)))
          for key in ['low','central','high','null','unsafe']
          for mu,harm,b,s,*_ in [P['scenarios'][key]]
          for m,g in [(.005,.005),(.01,.01),(.02,.015),(.03,.01)]],check)
    table('review_hours',[dict(package=k,families=n,design_review=12,trace_audit=math.ceil(n*.1)*r*6/60,
               two_readers=2*2*n*2/60 if k=='expanded' else 0,
               adjudication=.15*2*n*3/60 if k=='expanded' else 0)
          for k,n,r in [('pilot',P['pilot'],2),('core90',chosen[.9],1),
                       ('dual90',chosen['dual'],1),('expanded',chosen['dual'],1)]],check)


def main(check):
    benchmark(check)
    budget_ns = {affordable(b,package(m,u)[-2]*(1 if u=='cap' else 1.2))
                 for b,m,u in itertools.product(P['budgets'],P['tariffs'],P['usage'])}
    grid = sorted(set(P['grid']) | set(range(384,4097,128)) | set(range(4608,8193,512)))
    data, targets, chosen = {}, [], {}
    for key in P['scenarios']:
        ns = set(grid if key in ('low','central','high','null') else P['grid']+[1536,2048,4096])
        if key in ('central','null'):
            ns.update(budget_ns-{0})
        for n in sorted(ns):
            data[key,n] = mc(key,n)
        if key in ('low','central','high','null'):
            for target in [.8,.9]:
                criterion = 'exclude' if key=='null' else 'joint'
                prev = None
                for n in grid:
                    row = data[key,n]
                    p = row[criterion]
                    se = math.sqrt(p*(1-p)/R)
                    if p-2*se >= target:
                        break
                    prev = n
                else:
                    n = None
                if key=='central':
                    chosen[target] = n
                targets.append(dict(scenario=key,target=target,decision=criterion,n=n,
                    prev_n=prev,prev_p=data[key,prev][criterion] if prev else None,
                    probability=p if n else None,se=se if n else None,
                    width=row['mean_width'] if n else None,
                    usd_mini=n*package('mini','base')[-2] if n else None))
    chosen['dual'] = max(chosen[.9], targets[-1]['n'])
    for key in P['scenarios']:
        for n in chosen.values():
            if n and (key,n) not in data:
                data[key,n]=mc(key,n)
    table('mc',[data[k] for k in sorted(data)],check)
    table('targets',targets,check)
    costs(chosen,data,check)
    supplements(targets,chosen,data,check)
    print(len(data),'cells',chosen,'CPU seconds',round(time.process_time()-START,2))


if __name__ == '__main__':
    main('--check' in sys.argv)
