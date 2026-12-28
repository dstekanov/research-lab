"""Different path from author. Condition on unobserved count and then on gain sign."""
from common import save,BASE
import numpy as np
from scipy.stats import binom,beta
import math,time,csv
start=time.process_time()
def wealth(x,m):
    return np.log((1+.05*m+.95*x)/(1+m))
def cut(n,m,mu,sd,bound):
    a,b=wealth(mu-sd,bound),wealth(mu+sd,bound)
    return max(0,math.floor((np.log(40)-m*np.log(.05)-(n-m)*a)/(b-a))+1)
def tails(n):
    return int(binom.ppf(.025,n,.02))-1
def exact(n,m=0,b=.1,h=.08):
    size=n-m
    ks=np.arange(size+1)
    pm=binom.pmf(ks,size,.5)
    select=(ks>=cut(n,m,.03,b,.01))&(pm>1e-18)
    k=ks[select,None]
    hmin=cut(n,m,0,h,-.01)
    if len(k)==0:return [1.,0.,0.,0.,0.,0.,0.]
    # Favorable guard positive with probability .7 on positive gain.
    lo=max(0,int(k.min()*.7-6*math.sqrt(size)))
    nums=np.arange(lo,min(size,int(k.max()*.7+6*math.sqrt(size)))+1)
    g=(binom.pmf(nums,k,.7)*binom.sf(hmin-nums-1,size-k,.3)).sum(axis=1)
    parts=[pm[select] @ (g**i) for i in range(4)]
    parts+=[parts[-1]*binom.cdf(tails(n)-m,size,.005)]
    parts+=[parts[-1]*(1-.25**size)]
    return list(-np.diff([1]+parts))+[parts[-1]]
def width(n,b):
    k=np.arange(n+1)
    expected=0.
    for sign in [1,-1]:
        a,z=sign*(.03-b),sign*(.03+b)
        left,right=np.full(n+1,-1.),np.ones(n+1)
        for _ in range(49):
            t=(left+right)*.5
            high=(n-k)*wealth(a,t)+k*wealth(z,t)>math.log(40)
            left=np.where(high,t,left)
            right=np.where(high,right,t)
        expected-=left @ binom.pmf(k,n,.5)
    return expected
def main():
    rows=[]
    for m in range(26):
        p=binom.pmf(m,1920,.002)
        v=exact(1920,m)
        rows.append(dict(m=m,mass=p,log_penalty=m*math.log(.05),
            required_good_guard=cut(1920,m,0,.08,-.01),**dict(zip(['fail_gain','fail_I','fail_S','fail_O','fail_tail','fail_read','pass'],v)),contribution=p*v[-1]))
    save('missing',rows)
    print('conditional sum',sum(i['contribution'] for i in rows))
    wd=[]; adj=[]
    for n,b,h in [(768,.06,.05),(1152,.1,.08),(1408,.1,.08),(5632,.15,.12),(7168,.15,.12)]:
        v=width(n,b)
        normal=3.92*b/math.sqrt(n)
        wd.append(dict(n=n,sd=b,normal=normal,exact=v,excess=v-normal,large_n_approx=.95*b*b/(1-.03**2),finite_approx=2*math.log(40)/(.95*n)))
        for j in [n-1,n,n+1]:
            adj.append(dict(n=j,sd=b,pass_rate=exact(j,0,b,h)[-1],tail_max=tails(j),guard_min=cut(j,0,0,h,-.01)))
    save('widths',wd)
    save('neighbors',adj)
    rows=[]
    for n in [32,64,128,182,183,204,256,768,1152,1408,1792,1920,2041]:
        for k in sorted({0,1,2,3,max(0,tails(n)),max(0,tails(n)+1)}):
            rows.append(dict(n=n,k=k,upper=beta.ppf(.975,k+1,n-k),tail_max=tails(n),
                max_severe_prob=.02,exclusion=binom.sf(cut(n,0,0,.1,-.01)-1,n,.5)))
    save('severe',rows)
    print('204',exact(204),'CPU',time.process_time()-start)
    assert time.process_time()-start<420
if __name__=='__main__':
    main()
