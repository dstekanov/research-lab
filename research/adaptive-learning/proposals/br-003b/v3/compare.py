"""Reconcile all author MC rows and run untouched reviewer code for missing sizes."""
import csv, math, os, shutil, sys, tempfile
from pathlib import Path
from common import BASE,save
from packets import issue
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
author=rows(BASE.parent/'tables/mc.csv')
review={(v['scenario'],v['N']):v for file in ('synthetic','supplemental') for v in rows(BASE/'R1/first'/(file+'.csv'))}
fields=dict(joint='advance',benefit='gain',isolated='I',stable='S',outside='O',tail='tail',
            read='read',exclude='exclude',harm='harm',inconclusive='undecided',
            coverage_b='cover_gain',coverage_i='cover_I',coverage_s='cover_S',coverage_o='cover_O')
data=[]
with tempfile.TemporaryDirectory() as folder:
    dest=Path(folder)
    issue(dest)
    for k in ['R1','R2','R3','H5']:
        owner=BASE/k if k!='H5' else BASE.parent/'h5-review'
        assert (dest/k/'SHA256SUMS').read_bytes()==(owner/'INPUT.sha256').read_bytes()
    os.chdir(dest/'R1')
    sys.path.insert(0,str(BASE/'R1/first'))
    import check
    for r in author:
        key=(r['scenario'],r['n'])
        a=review.get(key)
        if a is None:a=check.decision(key[0],list(check.cfg['scenarios']).index(key[0]),int(key[1]))
        d=dict(scenario=key[0],n=key[1],source='frozen' if key in review else 'post-freeze')
        for x,y in fields.items():
            p=float(r[x]);q=float(a[y])
            s=math.sqrt((p*(1-p)+q*(1-q))/20000)
            d[x+'_author']=p;d[x+'_R1']=q;d[x+'_diff']=q-p
            d[x+'_within_reference']=int(abs(p-q)<=5*s+.0001)
        data.append(d)
    os.chdir(BASE)
assert len(data)==362
save('reconciliation',data)
print('flags',[(d['scenario'],d['n'],k) for d in data for k,v in d.items() if k.endswith('reference') and not v][:20])
