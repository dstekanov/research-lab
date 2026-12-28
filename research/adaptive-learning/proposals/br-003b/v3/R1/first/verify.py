"""Second implementation. Conditional sign counts and direct probability summation."""
import csv, json, math, time
from pathlib import Path
import numpy as np
from scipy.stats import binom, beta, norm, nct, t
from scipy.special import bdtr, bdtrc
start=time.process_time()
def checktime():
    if time.process_time()-start>418: raise TimeoutError("CPU limit")
out=Path("output")
cfg=json.loads(Path("assumptions.json").read_text())
def table(name,rows):
    with (out/(name+".csv")).open("x",newline="") as f:
        w=csv.DictWriter(f,list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def read(name):
    with (out/(name+".csv")).open() as src:
        return list(csv.DictReader(src))
def logbet(x,m=.01):
    return np.log(.05+.95*(1+x)/(1+m))
def logup(x,m=.01):
    return logbet(-x,-m)
def critcounts(n,mu,sd,sg):
    counts=np.arange(n+1)
    ok=(n-counts)*logbet(mu-sd)+counts*logbet(mu+sd)>math.log(40)
    no=(n-counts)*logup(mu-sd)+counts*logup(mu+sd)>math.log(40)
    guard=(n-counts)*logup(-sg)+counts*logup(sg)>math.log(40)
    tail=beta.ppf(.975,counts+1,n-counts)<.02
    return ok,no,guard,tail
def joint(n,sc):
    mu,_,sd,sg,rho,p,no_read,_=cfg["scenarios"][sc]
    ok,no,guard,tail=critcounts(n,mu,sd,sg)
    idx=list(cfg["scenarios"]).index(sc)
    gen=np.random.Generator(np.random.PCG64(np.random.SeedSequence([27122026,idx,n])))
    B=gen.binomial(n,.5,20000)
    gplus=(1+rho)/2
    gminus=(1-rho)/2
    G=gen.binomial(B[:,None],gplus,(20000,3))+gen.binomial(n-B[:,None],gminus,(20000,3))
    E=gen.binomial(n,p,20000)
    readok=gen.binomial(n,1-no_read,20000)>0
    accept=ok[B]&guard[G].all(axis=1)&tail[E]&readok
    if sc=="null":
        return no[B].mean(),binom.cdf(no.sum()-1,n,.5)
    # Truncate only outside Hoeffding windows, omitted probability <= 8 exp(-72).
    kvals=np.arange(n+1)
    kvals=kvals[ok & (abs(kvals-n/2)<=6*np.sqrt(n))]
    m=int(guard.sum()-1)
    result=0.
    for block in range(0,len(kvals),64):
        ks=kvals[block:block+64,None]
        j=np.arange(max(0,int(ks.min()*gplus-6*np.sqrt(n))),
                    min(n,math.ceil(ks.max()*gplus+6*np.sqrt(n)))+1)
        z=m-j
        q=binom.pmf(j,ks,gplus)*binom.cdf(z,n-ks,gminus)
        result+=np.sum(binom.pmf(ks[:,0],n,.5)*q.sum(axis=1)**3)
    return accept.mean(),result*binom.cdf(tail.sum()-1,n,p)*(1-no_read**n)
lookup={(r["scenario"],int(r["N"])):r for r in read("synthetic")}
selected={(r["scenario"],int(r[col])) for r in read("screens") for col in ("previous_N","N")}
selected.update((sc,n) for sc in ("central","null") for n in (492,832,1152,1280,1322,1408,1792,1920))
check=[]
for sc,n in sorted(selected):
    checktime()
    another,calc=joint(n,sc)
    key="exclude" if sc=="null" else "advance"
    first=float(lookup[sc,n][key])
    se=math.sqrt(calc*(1-calc)/20000)
    check.append(dict(scenario=sc,N=n,decision=key,mc1=first,mc2=another,summed=calc,
                      exact_minus2mcse=calc-2*se,mc1_z=(first-calc)/se if se else None,mc2_z=(another-calc)/se if se else None))
table("verification",check)
bench=[]
for sd,gap,meaning in [(.06,.02,"low positive"),(.1,.02,"central positive"),(.15,.02,"high positive"),
                       (.05,.01,"low guard"),(.08,.01,"central guard"),(.12,.01,"high guard"),(.1,.01,"null exclusion")]:
    for level in [.8,.9]:
        z=math.ceil(((norm.ppf(.975)+norm.ppf(level))*sd/gap)**2)
        def power(n):
            return nct.sf(t.ppf(.975,n-1),n-1,math.sqrt(n)*gap/sd)
        N=z
        while power(N)<level: N+=1
        while power(N-1)>=level: N-=1
        bench.append(dict(label=meaning,p=level,normal=z,nct=N,nct_previous=power(N-1),nct_power=power(N)))
table("benchmarks",bench)
def endpoint(x,y,pair_count,mult=40):
    lo,hi=-1.,1.
    for _ in range(70):
        mid=(lo+hi)/2
        if mid<=-1 or mid>=1: break
        if pair_count*(logbet(x,mid)+logbet(y,mid))>math.log(mult): lo=mid
        else: hi=mid
    return (lo+hi)/2
endpoints=[]
for sc,mu,sigma,f in [("null",0,.1,logup),("central",.03,.1,logbet),("guard",0,.08,logup),("high_guard",0,.12,logup),("flat",0,0,logup)]:
    growth=(f(mu+sigma)+f(mu-sigma))/2
    for n in (384,1024,1152,1322,1408,1920,8192):
        lo=endpoint(mu+sigma,mu-sigma,n/2)
        hi=-endpoint(-mu-sigma,-mu+sigma,n/2)
        assert lo<=mu<=hi
        assert (lo>.01)==(n*(logbet(mu+sigma)+logbet(mu-sigma))/2>math.log(40))
        assert (hi<.01)==(n*(logup(mu+sigma)+logup(mu-sigma))/2>math.log(40))
        endpoints.append(dict(scenario=sc,N=n,mean=mu,lower=lo,upper=hi,growth=growth,
             missing_critical_growth=growth/(growth-math.log(.05)),growth_at_002=.998*growth+.002*math.log(.05),
             missing_break_even_count=(n*growth-math.log(40))/(growth-math.log(.05))))
table("intervals",endpoints)
tailrows=[]
for n in (32,64,128,182,183,256,384,492,512,768,832,1024,1152,1280,1322,1408,1792,1920,4096,7168):
    counts=np.arange(n+1)
    mx=int(np.sum(beta.ppf(.975,counts+1,n-counts)<.02)-1)
    mn=int(n+1-np.sum(beta.ppf(.00625,counts,n-counts+1)>.02))
    tailrows.append(dict(N=n,U_zero=1-.025**(1/n),max_severe_pass=mx,min_severe_harm=mn,
          pass_at_005=binom.cdf(mx,n,.005),pass_at_02=binom.cdf(mx,n,.02),harm_at_02=binom.sf(mn-1,n,.02)))
table("severe",tailrows)
print("CPU seconds",time.process_time()-start)
