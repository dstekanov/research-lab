"""Opportunity counts and human-review load. No labels or outcomes sampled."""
import math,time,csv,io,sys
from pathlib import Path
from scipy.stats import binom,norm
start=time.process_time()
def size(p,k):
    a,b=0,k
    while binom.sf(k-1,b,p)<.95:
        b*=2
    while a+1<b:
        m=(a+b)//2
        if binom.sf(k-1,m,p)>=.95:b=m
        else:a=m
    assert binom.sf(k-1,b-1,p)<.95<=binom.sf(k-1,b,p)
    return b
def rows():
    for p in [.001,.01,.05,.10]:
        # effective independent opportunities, two reader minutes per opportunity per reader
        precision=lambda v:math.ceil(norm.ppf(.975)**2*v/(.25*p)**2)
        det=size(p,1)
        need=size(p*.25,100)
        q=.90*p+.005*(1-p)
        yield dict(p=p,any95=det,precision=precision(p*(1-p)),eligible95=need,
            clustered_precision=math.ceil(precision(p*(1-p))*1.6),
            corrected_precision=precision(q*(1-q)/.895**2),
            ppv=round(.90*p/q,6),reader_hours=round(8*need/60,2),
            adjudication_hours=round(.15*2*3*need/60,2),p_zero_1920=round((1-p)**1920,8))
data=list(rows())
buf=io.StringIO()
w=csv.DictWriter(buf,fieldnames=data[0],lineterminator='\n')
w.writeheader()
w.writerows(data)
path=Path(__file__).with_name('feasibility.csv')
if '--check' in sys.argv:
    assert path.read_text()==buf.getvalue()
else:path.write_text(buf.getvalue())
assert time.process_time()-start<60
