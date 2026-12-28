"""Rebuild counts from prefixes and evaluate conditional funding scenarios."""
from common import BASE,read,save
from statistics_check import cut,wealth
from scipy.stats import binom
from itertools import product
import numpy as np
import csv,math
def ledger(extended,style,n,r):
    calls=inp=out=ops=0
    steps=[(j,0) for j in range(26) for i in range(2*(1+(j>=17)+(j>=18)))]
    if extended:steps+= [(j,80) for j,x in steps]+[(18,0)]*8+[(18,512)]*8
    f,b,extra,y,factor,sec,rounds={
        'base':(600,8,200,40,1.02,2,[1,2]),
        'high':(850,12,420,96,1.05,5,[2,3]),
        'cap':(4096,0,0,192,1,30,[4])}[style]
    for j,supp in steps:
        for k in rounds:
            ops+=min(k-1,2)/len(rounds)
            for i in range(k):
                calls+=1
                inp+=f+b*j+extra*i+(supp if style!='cap' else 0)
                out+=y
    m=n*r*factor/len(rounds)
    c,a,z=calls*m,inp*m,out*m
    usd=(a*.75+z*4.5)/1e6
    path=c/n*sec
    return dict(n=n,repeats=r,style=style,package='expanded' if extended else 'core',
            decisions=len(steps)*n*r,rows=sum(j for j,s in steps)*n*r,ops=ops*n*r,requests=c,
            input=a,output=z,usd=usd,reserve=usd*(1 if style=='cap' else 1.2),
            rpm=960/sec,tpm=960/sec*(a+z)/c,serial_family_s=path,
            hours=max(math.ceil(n/16)*path/3600,c/270000,(a+z)/54000000),
            slow_hours=max(math.ceil(n/16)*path/3600,c/12000,(a+z)/6000000))
def bridge(n):
    signs=np.array(list(product([-1,1],repeat=4)))
    # Match v2 random draws, sign law only. No additional severe measurements.
    p=.5*((1-.4*signs[:,0,None]*signs[:,1:])/2).prod(1)
    x=signs*[.10,.08,.08,.08]+[.03,0,0,0]
    rng=np.random.default_rng([20261227,1,n])
    c=rng.multinomial(n,np.r_[p,0.],20000)[:,:16]
    good=(c@wealth(x*[1,-1,-1,-1],np.array([.01,-.01,-.01,-.01]))>np.log(40)).all(1)
    good&=binom.cdf(rng.binomial(n,.005,20000),n,.02)<.025
    good&=rng.binomial(n,.75,20000)>0
    return good.mean(),(good&(c@wealth(2*x[:,0]+x[:,1],0)>np.log(40))).mean()
def main():
    prices=[ledger(ext,style,n,r) for ext,n,r in [(False,32,2),(False,1920,1),(True,1920,1)] for style in ['base','high','cap']]
    save('price',prices)
    base,high,cap=[ledger(False,key,1,1)['usd'] for key in ('base','high','cap')]
    policies={(v['scenario'],int(v['n'])):float(v['pass_rate']) for v in read('policies')}
    grid=[]
    with (BASE.parent/'tables/mc.csv').open() as f:
        old={int(v['n']):float(v['joint']) for v in csv.DictReader(f) if v['scenario']=='central'}
    for budget in [25,100,250,500]:
        for mode,n in [('expected',int(budget/(1.2*base))),('guaranteed',int(budget/cap))]:
            a,b=bridge(n)
            assert abs(a-old[n])<1e-8
            # To start final family, reserve one full cap after N−1 completed pairs.
            maxhigh=math.floor((budget-cap-(n-1)*base)/(high-base))
            grid.append(dict(budget=budget,mode=mode,n=n,r2=n//2,base=n*base,cap=n*cap,
                v2=a,bridge=b,half=policies['half',n],full=policies['idealized',n],
                random_null=binom.sf(cut(n,0,0,.1,-.01)-1,n,.5),
                stop05=binom.sf(maxhigh,n-1,.05),stop10=binom.sf(maxhigh,n-1,.10),
                stop_high=int((n-1)*high+cap>budget)))
    save('budget',grid)
    print('1920 v2 bridge',bridge(1920))
if __name__=='__main__':main()
