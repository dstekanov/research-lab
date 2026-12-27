"""Open arithmetic over A-only bit strings. No solver inputs or evaluation instances."""
from itertools import product
from pathlib import Path
import time
import numpy as np
from common import save
start=time.process_time()
def evaluate(t):
    # Fix old=1 by label symmetry, then reflect everything to last=1.
    j=(t-19)//2+1
    bits=np.array(list(product((0,1), repeat=8+j)))
    x=bits[:,:8]
    post=bits[:,8:]
    h=np.c_[x,np.zeros(len(bits),int),post]
    y=h[:,-1].astype(bool)
    z=np.where(y[:,None],h,1-h)
    k=x.sum(1)
    weights=[]
    truths=[]
    for r,p in product((.6,.95),(0,1)):
        match=(post==1-p).sum(1)
        weights.append(r**(k+match)*(1-r)**(8+j-k-match)/4)
        truths.append(np.where(y!=p,r,1-r))
    w=np.array(weights)
    q=np.array(truths)
    mass=w.sum(0)
    moment=(q*w).sum(0)
    assert abs(mass.sum()-1)<1e-10
    def group(labels):
        _,ids=np.unique(labels,return_inverse=True)
        return (np.bincount(ids,moment)/np.bincount(ids,mass))[ids]
    forecasts={'prior/step':np.full(len(h),.5),'frequency':z.mean(1),'copy':np.ones(len(h))}
    for a in (1,2,4,8,z.shape[1]):
        forecasts['window'+str(a)]=z[:,-a:].mean(1)
        forecasts['Bayes'+str(a) if a<z.shape[1] else 'full']=group(z[:,-a:]@(2**np.arange(a)))
    # Heuristic reads the schedule but retains just a bin of early reliability.
    forecasts['one-bit']=group(k>=7) if j==1 else group((k>=7)*10+z[:,-j:].sum(1))
    forecasts['count']=group(k*10+z[:,-j:].sum(1))
    forecasts['vote']=np.where(z[:,-4:].sum(1)>2,1.,np.where(z[:,-4:].sum(1)<2,0.,.5))
    e=b=np.full(len(h),.5)
    for obs in z.T:
        e=e+.3*(obs-e)
        prior=.1+.8*b
        b=prior*np.where(obs,.85,.15)/np.where(obs,.15+.7*prior,.85-.7*prior)
    forecasts['delta']=e
    forecasts['switch']=.15+.7*(.1+.8*b)
    forecasts['hidden']=q
    assert np.max(abs(forecasts['count']-forecasts['full']))<1e-10
    opt=(forecasts['full']-q)**2+q*(1-q)
    risks=[]
    for name,pred in forecasts.items():
        loss=(pred-q)**2+q*(1-q)
        for idx,label in enumerate(['.60 I','.60 P','.95 I','.95 P','all']):
            a=w if idx==4 else w[idx:idx+1]*4
            risks.append(dict(t=t,rule=name,stratum=label,risk=np.sum(a*loss),
                              regret=np.sum(a*(loss-opt)),sd_prediction=np.sqrt(np.sum(a*(pred-np.sum(a*pred))**2))))
    pairs=[]
    for size in (1,2,4,8):
        ids=z[:,-size:]@(2**np.arange(size))
        for u in np.unique(ids):
            ok=ids==u
            pp=forecasts['full'][ok]
            weight=mass[ok]
            pairs.append(dict(t=t,length=size,last_oriented_to_one=''.join(map(str,z[ok][0,-size:])),
                mass=weight.sum(),minimum=pp.min(),maximum=pp.max(),
                below_075=weight[pp<.75].sum(),at_least_075=weight[pp>=.75].sum(),
                resolution=np.sum(weight*(pp-forecasts['Bayes'+str(size)][ok])**2)))
    return risks,pairs
def validation(seed):
    # New shared noise per family, average branches before computing SE.
    rng=np.random.default_rng(seed)
    n=100000
    r=rng.choice([.60,.95],n)
    k=rng.binomial(8,r)
    a=.6**k*.4**(8-k)
    b=.95**k*.05**(8-k)
    p=(.52*a+.905*b)/(a+b)
    same=(rng.random((2,n))<r)
    y=(same[0]==same[1]).astype(int)
    gain=(y-.7125)**2-(y-p)**2
    return dict(seed=seed,n=n,gain=gain.mean(),se=gain.std(ddof=1)/np.sqrt(n))
def main():
    data=[]; pairs=[]
    for t in range(19,26,2):
        d,m=evaluate(t)
        data+=d
        pairs+=m
    save('rules',data)
    save('suffix',pairs)
    val=[validation(s) for s in [35031,35032]]
    true=sum(i['resolution'] for i in pairs if i['t']==19 and i['length']==1)
    assert all(abs(i['gain']-true)<5*i['se']+.0001 for i in val)
    save('validation',val)
    assert time.process_time()-start<420
if __name__=='__main__':
    main()
