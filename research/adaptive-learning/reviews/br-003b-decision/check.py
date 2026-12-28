"""Deterministic algebra on supplied aggregates only. CPython 3.12 standard library."""
from math import ceil, exp, lgamma, log, log1p, sqrt, fsum

def mass(n,p,k):
    return exp(lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)+k*log(p)+(n-k)*log1p(-p))
def at_least_100(n,p):
    return 1-fsum(mass(n,p,k) for k in range(100))
def need_100(p):
    lo,hi=99,ceil(200/p)
    while hi>lo+1:
        mid=(hi+lo)//2
        if at_least_100(mid,p)>=.95:
            hi=mid
        else:
            lo=mid
    return hi
print('R1 / normal widths (comparison only)')
for n,s in [(768,.06),(1152,.1),(1408,.1),(5632,.15),(7168,.15)]:
    print(n,s,round(2*1.96*s/sqrt(n),6))
print('R1 / absolute gap in independent MC standard errors, 20k draws each')
for a,b in [(.98925,.99080),(.92630,.92235),(.33710,.33585),(.22355,.22340)]:
    print(a,b,round(abs(a-b)/sqrt((a*(1-a)+b*(1-b))/20000),3))
cond=[.9902188,.9050,.5892,.1634,.0147]
weights=[mass(1920,.002,k) for k in range(5)]
base=fsum(w*c for w,c in zip(weights,cond))
tail=1-sum(weights)
print('R1 / expected missing, P(no missing), P(>=5), positive lower and upper if monotone tail')
print(1920*.002,weights[0],tail,base,base+tail*cond[-1])
print('R1 / pilot 95% exact one-sided upper for zero events, minimum n for upper<.02')
print(1-.05**(1/32),ceil(log(.05)/log(.98)))
print('R1 / costs from rounded millions, max rounding uncertainty')
print([round(.75*i+4.5*o,6) for i,o in [(6.69,.34),(200.67,10.11),(471.68,22.09)]],.005*(.75+4.5))
print('R1 / affordable complete families under linear unit assumptions')
for b in (25,100,250,500):
    print(b,int(b*1920/235.17),int(b*1920/2599.65))
print('R2 / implied gain on isolated branch')
isolated=2*.0975+.04
print(round(isolated,6),(isolated-.04)/2)
print('R2 / noise reduction with same constant stored forecast on both branches')
for y in (0,1):
    delta=sum((p-y)**2 for p in (.35,.65))/2-(.5-y)**2
    assert abs(delta-.0225)<1e-12
    print('outcome',y,'expected improvement',round(delta,6))
print('R3 / rounded table inputs')
full=.177510
last=.204844
print('calibrated last given symmetric flip rate',.2875*(1-.2875))
print('gap',last-full)
for k,x in [('four',.192920),('one_bit',.178859),('imbalance',.177989)]:
    print(k,'excess over full',round(x-full,6),'fraction recovered',round((last-x)/(last-full),6))
print('minimum D for gain .03',full+.03,'minimum D for .01',full+.01,'gain among 75% for .03',.03/.75)
print('correction scenarios at adoption .75 with half and full interpolation')
print([round(.75*(1-(1-f)**2)*.0273338,8) for f in (.5,1)])
print('H5 / rate, n for one, probability in 32, n for 100 at all usable, n at 25% usable, quoted n, implied probability at 25%')
for p,n in zip((.001,.01,.05,.10),(467980,46790,9351,4671)):
    print(p,ceil(log(.05)/log1p(-p)),round(1-(1-p)**32,6),need_100(p),need_100(.25*p),n,round(at_least_100(n,.25*p),7))
