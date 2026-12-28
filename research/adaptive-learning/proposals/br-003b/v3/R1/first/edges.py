"""Numerical binomial checks of extreme MC cells selected for audit."""
from scipy.stats import binom
import numpy as np, csv
from pathlib import Path
rows=[]
for n,p in [(10917,.005),(5632,.02),(680,.02)]:
    counts=np.arange(n+1)
    pmf=binom.pmf(counts,n,p)
    reject_high=binom.cdf(counts,n,p)<.025
    reject_low=binom.sf(counts-1,n,p)<.025
    harm=binom.sf(counts-1,n,p)<.00625
    rows.append(dict(n=n,risk=p,upper_cross=pmf[reject_high].sum(),coverage=pmf[~(reject_high|reject_low)].sum(),
                     lower_harm_cross=pmf[harm].sum()))
with Path("output/edges.csv").open("x",newline="") as f:
    w=csv.DictWriter(f,list(rows[0]))
    w.writeheader()
    w.writerows(rows)
