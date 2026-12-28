"""Supplementary synthetic stress tests. Sum over missing families with no new RNG."""
import time
start=time.process_time()
from pathlib import Path
import csv, math, json
import numpy as np
from scipy.stats import binom
def timer():
    if time.process_time()-start>418: raise TimeoutError("CPU limit")
out=Path("output")
def export(name,rows):
    with (out/(name+".csv")).open("x",newline="") as f:
        w=csv.DictWriter(f,list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def read(file):
    with (out/(file+".csv")).open() as f:
        return list(csv.DictReader(f))
def count(n,low,high,m,sign):
    c=np.arange(n+1)
    f=lambda x: np.log1p(.95*sign*(x-.01)/(1+sign*.01))
    good=c*f(high)+(n-c)*f(low)+m*math.log(.05)>math.log(40)
    if sign<0: return int(good.sum()-1)
    return int(n+1-good.sum())
def probability(n,m,tail):
    # n observed, m unknown. Affected contrasts all filled against each tested direction.
    null=binom.cdf(count(n,-.1,.1,m,-1),n,.5)
    expok=binom.cdf(tail-m,n,.005)*(1-.25**n)
    bmin=count(n,-.07,.13,m,1)
    gmax=count(n,-.08,.08,m,-1)
    ok=0.
    if gmax<0 or bmin>n or expok==0: return 0.,null
    low=max(bmin,int(n/2-6*math.sqrt(n)))
    high=min(n,math.ceil(n/2+6*math.sqrt(n)))
    for first in range(low,high+1,64):
        z=np.arange(first,min(first+64,high+1))[:,None]
        j=np.arange(max(0,int(.3*z.min()-6*math.sqrt(n))),min(n,math.ceil(.3*z.max()+6*math.sqrt(n)))+1)
        s=(binom.pmf(j,z,.3)*binom.cdf(gmax-j,n-z,.7)).sum(axis=1)
        ok+=np.dot(binom.pmf(z[:,0],n,.5),s**3)
    return ok*expok,null
sensitivity=[]
for N in (1024,1152,1322,1408,1920,4096,8192):
    mmax=int(binom.ppf(1-1e-12,N,.002))
    tail=int(np.sum(binom.cdf(np.arange(N+1),N,.02)<.025)-1)
    cond=[]
    for M in range(mmax+1):
        timer()
        cond.append(probability(N-M,M,tail))
    for rate in (0,.0001,.0005,.001,.002):
        p=binom.pmf(np.arange(mmax+1),N,rate)
        p1,p0=np.dot(p,cond)
        sensitivity.append(dict(N=N,family_missing=rate,independent_slot_rate=1-(1-rate)**(1/20),
                 any_missing=1-(1-rate)**N,advance_central=p1,exclude_null=p0,omitted_missing_mass=binom.sf(mmax,N,rate)))
    print(N,time.process_time()-start,flush=True)
export("missing",sensitivity)
costs=[]
for row in read("rates"):
    for N in (1152,1322,1408,1920,5632,7168):
        paid,attempts,s,inp,op,price,pad=[float(row[c]) for c in ("calls","attempts","seconds","input","output","usd_reserved","padded_if_retry_fraction_of_calls")]
        hours=max(math.ceil(N/16)*s/3600,attempts*N/270000,(inp+op)*N/54000000)
        costs.append(dict(plan=row["plan"],model=row["model"],usage=row["usage"],N=N,
             paid_calls=N*paid,USD=N*price,USD_including_pilot=(N+64)*price,USD_padded=N*pad,rough_hours=hours,
             USD_if_all_attempts_billed_cap_only=N*price*4/3 if row["usage"]=="cap" else None))
export("combined",costs)
print("CPU seconds",time.process_time()-start)
