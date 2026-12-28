"""Independent pre-launch design arithmetic only. Run under R1 via python3.11 -B output/check.py."""
import os
for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS"):
    os.environ[name]="1"
import numpy as np, scipy
from scipy.stats import binom,beta,norm,t,nct
import csv, sys, time, hashlib, json, math
from itertools import product
from pathlib import Path
from datetime import datetime,timezone
start=time.process_time()
for item in Path("SHA256SUMS").read_text().splitlines():
    digest,filename=item.split("  ")
    assert hashlib.sha256(Path(filename).read_bytes()).hexdigest()==digest
cfg=json.loads(Path("assumptions.json").read_text())
out=Path("output")
trials=cfg["runs"]
d,g,e,k=map(cfg.get,["delta","harm","tail","bet"])
def put(name,rows):
    with (out/(name+".csv")).open("x",newline="") as f:
        wr=csv.DictWriter(f,list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
def timer():
    if time.process_time()-start>cfg["cpu_seconds"]-2:
        raise TimeoutError("Calculation terminated at CPU limit")
def rates():
    # retries assumed as fraction of decisions, pre-dispatch and unbilled
    for expanded,tariff,usage in product((False,True),cfg["tariffs"],cfg["usage"]):
        nodes=[1]*17+[2]+[3]*8
        slots=sum(nodes)
        h=sum(j*n for j,n in enumerate(nodes))
        assert (slots,h)==(43,686)
        a,b,turns,extra,y,r,s=cfg["usage"][usage]
        hard=usage=="cap"
        n=(4*slots+16 if expanded else 2*slots)
        past=(4*h+16*18 if expanded else 2*h)
        surcharge=(2*slots*80+8*512 if expanded and not hard else 0)
        requests=n*(1+turns)
        attempts=requests+n*(1 if hard else r)
        inputs=(a*n+b*past+surcharge)*(1+turns)+extra*n*(turns+max(0,turns-1))
        outputs=y*requests
        usd,cached,usdout=cfg["tariffs"][tariff]
        cost=(inputs*usd+outputs*usdout)*1e-6
        price=cost*(1 if hard else 1.2)
        yield dict(plan="expanded" if expanded else "core",model=tariff,usage=usage,
                   decisions=n,past=past,calls=requests,attempts=attempts,input=inputs,output=outputs,
                   seconds=s*attempts,usd=cost,usd_reserved=price,
                   padded_if_retry_fraction_of_calls=price*(1+r),
                   full_cache_illustration=(inputs*cached+outputs*usdout)*1e-6,
                   **{f"N_{v}":int(v/price) for v in cfg["budgets"]})
prices=list(rates())
if __name__=="__main__":
    put("rates",prices)
affordable={r[f"N_{b}"] for r in prices for b in cfg["budgets"]}
base=set(cfg["grid"])
extended=base|set(range(384,4097,128))|set(range(4608,8193,512))
def params(sc):
    b,h,sd,sg,rho,p,absent,miss=cfg["scenarios"][sc]
    if sc in ("nonuse","silent"):
        b*=(1-absent)/.75
    return b,h,sd,sg,rho,p,absent,miss
def support(sc):
    b,h,sd,sg,rho,p,absent,miss=params(sc)
    vals=[]
    for z,i,s,o in product((-1,1),repeat=4):
        prob=.5*math.prod((1+rho*z*w)/2 for w in [i,o])
        stable=h+s*sg
        if sc=="rare_skew":
            stable=.8 if s>0 else 0
            prob*=.0125 if s>0 else .9875
        else:
            prob*=(1+rho*z*s)/2
        vals.append((b+sd*z,i*sg,stable,o*sg,prob))
    v=np.array(vals)
    x,weights=v[:,:4],v[:,4]
    assert np.max(abs(2*x[:,0]+x[:,1]))<=1 and np.max(abs(x))<=1
    assert abs(weights.sum()-1)<1e-12
    return x,weights,np.array([b,0,.01 if sc=="rare_skew" else h,0])
def factors(x,m):
    return np.log1p(k*(x-m)/(1+m))
def decision(sc,idx,N):
    *_,p,absent,miss=params(sc)
    X,pr,mu=support(sc)
    rng=np.random.Generator(np.random.PCG64(np.random.SeedSequence([cfg["seed"],idx,N])))
    M=rng.binomial(N,miss,size=trials)
    obs=N-M
    counts=rng.multinomial(obs,pr)
    sev=rng.binomial(obs,p)
    use=rng.binomial(obs,1-absent)>0
    m=np.array([d,g,g,g])
    bad=M[:,None]*np.log(1-k)
    def reject(vals,bound):
        return counts@factors(vals,bound)+bad>math.log(40)
    lower=reject(X,m)
    upper=reject(-X,-m)
    badguard=(counts@factors(X[:,1:],g)+bad>math.log(160)).any(axis=1)
    safe=binom.cdf(sev+M,N,e)<.025
    harm=badguard|(binom.sf(sev-1,N,e)<.00625)
    covered=~(reject(X,mu)|reject(-X,-mu))
    cp=(binom.cdf(sev+M,N,p)>=.025)&(binom.sf(sev-1,N,p)>=.025)
    joint=lower[:,0]&upper[:,1:].all(axis=1)&safe&use
    excl=upper[:,0]
    assert not np.any(joint&(excl|harm))
    events=dict(advance=joint,exclude=excl,harm=harm,both_exclude_harm=harm&excl,
                undecided=~(harm|joint|excl),gain=lower[:,0],I=upper[:,1],S=upper[:,2],O=upper[:,3],
                all_guards=upper[:,1:].all(axis=1),tail=safe,read=use,any_missing=M>0,
                cover_gain=covered[:,0],cover_I=covered[:,1],cover_S=covered[:,2],cover_O=covered[:,3],cover_tail=cp)
    rec=dict(scenario=sc,N=N,main_grid=int(N in extended),budget_grid=int(N in affordable))
    rec.update({key:val.mean() for key,val in events.items()})
    for key in ["advance","exclude"]:
        rec[key+"_minus2se"]=rec[key]-2*math.sqrt(rec[key]*(1-rec[key])/trials)
    return rec
if __name__=="__main__":
    cells=[]
    for idx,sc in enumerate(cfg["scenarios"]):
        primary=sc in ("low","central","high","null")
        grid=(extended|affordable) if primary else (base|{1536,2048,3072,4096,8192})
        for N in sorted(grid):
            timer()
            cells.append(decision(sc,idx,N))
        print(sc,round(time.process_time()-start,3),flush=True)
    put("synthetic",cells)
    screens=[]
    for label,sc,goal in product(("design","union"),("low","central","high","null"),(.8,.9)):
        field="exclude" if sc=="null" else "advance"
        grid=[v for v in cells if v["scenario"]==sc and (label=="union" or v["main_grid"])]
        hit=next((i for i,x in enumerate(grid) if x[field+"_minus2se"]>=goal),None)
        prev=grid[hit-1] if hit is not None else grid[-1]
        row=grid[hit] if hit is not None else None
        screens.append(dict(grid=label,scenario=sc,decision=field,target=goal,
                 previous_N=prev["N"],previous_p=prev[field],previous_minus2se=prev[field+"_minus2se"],
                 N=row["N"] if row else None,p=row[field] if row else None,minus2se=row[field+"_minus2se"] if row else None))
    put("screens",screens)
    costs=[]
    for rec in prices:
        for task,N in [("pilot_twice",2*cfg["pilot"])]+[(q["scenario"]+"_"+str(q["target"]),q["N"]) for q in screens if q["grid"]=="union" and q["N"]]:
            latency=math.ceil(N/16)*rec["seconds"]/3600
            rpm=rec["attempts"]*N/4500/60
            tpm=(rec["input"]+rec["output"])*N/900000/60
            costs.append(dict(plan=rec["plan"],model=rec["model"],usage=rec["usage"],stage=task,N=N,
                  USD=N*rec["usd_reserved"],wave_hours=latency,rpm_hours=rpm,tpm_hours=tpm,rough_hours=max(latency,rpm,tpm)))
    put("costs",costs)
    print(sys.version,np.__version__,scipy.__version__,time.process_time()-start)
