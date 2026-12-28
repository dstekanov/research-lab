"""Paired, pre-reveal forecast functions integrated over the v2 task law."""
from common import save
from statistics_check import wealth
from scipy.stats import binom
from itertools import product
import numpy as np
import time
import resource
resource.setrlimit(resource.RLIMIT_CPU,(420,420))
start=time.process_time()
R=20000
def support(w=1,u=.75,d=.7125,stress=False):
    # d=None denotes saturated replay. y indicates a repeat of the last A bit.
    k=np.arange(9)
    a,b=binom.pmf(k,8,.6),binom.pmf(k,8,.95)
    prob=(a+b)/2
    q=(.52*a+.905*b)/(a+b)
    states=[]
    for j,use,y in product(range(9),[0,1],[0,1]):
        mass=prob[j]*(u if use else 1-u)*(q[j] if y else 1-q[j])
        if mass==0:continue
        dv,ds=(q[j],q[8-j]) if d is None else (d,d)
        c=dv+w*use*(q[j]-dv)
        cs=ds+w*use*(q[8-j]-ds)
        assert 0<=c<.95 and 0<=cs<.95 and c>.05 and cs>.05
        ld=(dv-y)**2
        lc=(c-y)**2
        x=ld-lc
        s=((cs-y)**2-(ds-y)**2)/4
        states.append([mass,x,s,ld,lc,use,y])
    z=np.array(states)
    assert abs(z[:,0].sum()-1)<1e-12
    return z.T
def simulate(i,name,n,w=1,u=.75,d=.7125,shock=.01,loss='none',stress=False):
    rng=np.random.default_rng([35010,i,n])
    p,x,s,ld,lc,use,y=support(w,u,d)
    # Complete population truth. Old I and new P forecasts are complements.
    means=np.array([p@x,p@x,-p@x,p@s+(.025 if stress else 0),shock*.2025/4])
    # For S21, an independently oriented random forecast differs by sqrt(.1).
    # It is independent of S19 errors by symmetry of the random orientation.
    raw=np.column_stack([x,x,-x,s,np.zeros(len(x))])
    rate=dict(request=1-(1-.002)**30,slot=1-(1-.002)**20).get(loss,.002)
    if loss=='none':rate=0.
    if loss=='difficult':
        hazard=(1-y)*rate/(p@(1-y))
        mix=np.r_[p*(1-hazard),p*hazard]
        whole=rng.multinomial(n,mix,R)
        good,bad=np.hsplit(whole,2)
        missing=bad.sum(1)
    else:
        if loss=='cluster':
            assert n%10==0
            missing=10*rng.binomial(n//10,rate,R)
        else:missing=rng.binomial(n,rate,R)
        good=rng.multinomial(n-missing,p)
        bad=rng.multinomial(missing,p)
    total=good+bad
    # B20 is independent of A. An extreme bet goes against the truth half the time.
    def other(size):
        a,b,_=rng.multinomial(size,[shock/2,shock/2,1-shock]).T
        return a,b
    a,b=other(n-missing)
    e,f=other(missing)

    if stress: rng.binomial(n,.5,R)  # retain the unused draw from the first frozen stream
    frac=(missing>0).mean()
    def decision(mode):
        omit=mode in ['whole','delete']
        counts=good if omit else total
        size=n-missing if mode=='delete' else np.full(R,n)
        read=counts@use>0
        av,bv=(a,b) if omit else (a+e,b+f)
        # E can only occur on the independent B20 shock in the complete law.
        upper_e=av.copy()
        if mode=='whole':upper_e+=missing
        if mode in ('local','invalid'):
            # E unknown on affected required comparison, overlap with known B events once.
            upper_e=a+missing
        if mode=='local' and loss=='Ppair':
            # I known. P lost in both arms. P gain in [-1,1].
            lower=raw.copy();upper=raw.copy()
            lower[:,0]=(x-1)/2;upper[:,0]=(x+1)/2
            lower[:,1]=-1;upper[:,1]=1
        elif mode=='local' and loss=='B':
            lower=raw.copy();upper=raw.copy()
            # B20 is the sole nonzero term in O. D known at .5.
            lower[:,4]=-.25/4;upper[:,4]=.75/4
            av,bv=a,b
        else:
            lower=raw.copy();upper=raw.copy()
            lower[:,0]=(x+ld-1)/2;upper[:,0]=(x+ld)/2
            lower[:,2]=-ld;upper[:,2]=1-ld
        # Score log evidence in either direction, retaining known paired contributions.
        def scores(sign,m):
            z=raw.copy()
            m=np.asarray(m)
            l=counts@wealth(sign*z,m)
            if mode=='whole':l+=missing[:,None]*np.log(.05)
            if mode in ('local','invalid'):
                v=np.where(sign>0,lower,upper)
                if mode=='invalid':
                    v[:,0]=(x+ld-1)/2
                    v[:,2]=1-ld
                l+=bad@(wealth(sign*v,m)-wealth(sign*z,m))
            # Replace fourth guard's zero with observed B20 events.
            for number,v in [(av,.6525/4),(bv,-.2475/4)]:
                l[:,4]+=number*(wealth(sign[4]*v,m[4])-wealth(0,m[4]))
            if stress:
                assert loss=='none'
                # Draw S21 jointly conditional on the multiset of S19 values.
                offset=np.sqrt(.1)
                for count,v in [(pos,(.1+offset)/4),(total-pos,(.1-offset)/4)]:
                    l[:,3]+=count@(wealth(sign[3]*(s+v),m[3])-wealth(sign[3]*s,m[3]))
            return l
        orient=np.array([1,1,-1,-1,-1])
        crit=np.array([.01,0,-.01,-.01,-.01])
        tests=scores(orient,crit)>np.log(40)
        safe=binom.cdf(upper_e,size,.02)<.025
        ok=tests.all(1)&safe&read
        old=tests[:,[0,2,3,4]].all(1)&safe&read
        opposite=scores(-orient,np.array([-.01,.01,.01,.01,.01]))
        exclude=opposite[:,0]>np.log(40)
        # If B20 itself is missing, a known severe contribution cannot be assumed.
        known=a if omit or (mode=='local' and loss=='B') else a+e
        harm=(opposite[:,1:]>np.log(200)).any(1)|(binom.sf(known-1,size,.02)<.005)
        cover=((scores(orient,orient*means)<=np.log(40))&
               (scores(-orient,-orient*means)<=np.log(40))).mean(0)
        false=means[0]<=.010000000001 or means[1]<=0 or max(means[2:])>=.01 or shock/2>=.02
        assert not (ok&(harm|exclude)).any()
        return dict(scenario=name,n=n,mode=mode,truth=means[0],sd=np.sqrt(p@(x-means[0])**2),
           harm_I=means[2],harm_S=means[3],harm_O=means[4],severe=shock/2,use=u,
           any_missing=frac,legacy_shape=old.mean(),pass_rate=ok.mean(),
           se=ok.std()/np.sqrt(R),exclude=exclude.mean(),harm=harm.mean(),
           gain=tests[:,0].mean(),P=tests[:,1].mean(),I=tests[:,2].mean(),S=tests[:,3].mean(),
           O=tests[:,4].mean(),tail=safe.mean(),read=read.mean(),min_coverage=cover.min(),
           false_advance=ok.mean() if false else '',runs=R)
    if stress:pos=rng.binomial(total,.5)
    modes=['complete'] if loss=='none' else ['recovered','whole','delete']
    if loss in ['C','Ppair','B','difficult','cluster']:modes+=['local']
    if loss=='C':modes+=['invalid']
    return [decision(m) for m in modes]
def main():
    scenarios=dict(negative=dict(w=-.25),null=dict(w=0),small=dict(w=.1),partial=dict(w=.25),
        half=dict(w=.5),idealized={},silent=dict(u=0),rare=dict(u=.001),low_read=dict(u=.25),
        universal=dict(u=1),fair_D=dict(d=.5),saturated=dict(d=None),rare_tail=dict(shock=.0002),
        tail_edge=dict(shock=.04),tail_harm=dict(shock=.08),stable_harm=dict(stress=True))
    sizes=[18,32,73,184,204,369,816,1408,1920,2041,4082]
    data=[]
    for i,(key,v) in enumerate(scenarios.items()):
        for n in sizes:
            data+=simulate(i,key,n,**v)
    save('policies',data)
    failure=[]
    for i,loss in enumerate(['C','Ppair','B','difficult','cluster','slot','request','family']):
        for j,w in enumerate([1,.25,0]):
            failure+=simulate(100+i*3+j,loss+str(w),1920,w=w,loss=loss)
    save('failures',failure)
    print(len(data),len(failure),'CPU',time.process_time()-start)
    assert time.process_time()-start<420
if __name__=='__main__':main()
