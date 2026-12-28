"""Merge immutable v2 pins and scoped new annotations. Run offline."""
import json,csv,io,re,sys
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parent
def emit(name,obj):
    s=json.dumps(obj,indent=2,ensure_ascii=False)+'\n'
    if '--check' in sys.argv:assert (p/name).read_text()==s,name
    else:(p/name).write_text(s)
old=json.loads((p.parent/'EVIDENCE-MATRIX.json').read_text())
src={x['id']:x for x in json.loads((p/'retrieval.json').read_text())}
axes='voluntary generic incompatible before durable access revision content equal cue_control transfer'.split()
with (p/'annotations.tsv').open() as f:
    notes={a['id']:a for a in csv.DictReader(f,delimiter='\t')}
new=dict(id='EVO',year=2026,title='EvoBelief: Falsifiable World Models for Self-Improving LLM Agents',url='https://arxiv.org/abs/2610.12789v1',origin='forward search',sha256=src['EVO']['sha256'],depth='new',H5='new')
matrix=[]
for i in [*old,new]:
    row={k:i[k] for k in ('id','title','year','url','origin','sha256','depth','H5')}
    k=i['id']
    row['canonical']=re.sub(r'v\d+$','',i['url']) if 'arxiv.org' in i['url'] else i['url'].rstrip('/')
    a=notes.get(k)
    row['review']='passages' if a else 'screen only'
    row['publication']=('AACL 2026 proceedings' if k=='N06' else 'arXiv preprint, venue unchecked' if 'arxiv.org' in i['url'] else 'not reverified')
    row['locator']=a['locator'] if a else i['locator']
    row['basis']=a['basis'] if a else 'Inherited screen only. No new feature judgment.'
    row['methods']='selected passages, complete runtime unknown' if a else 'not rechecked'
    s=a['flags'].replace(' ','') if a else '?'*11
    assert len(s)==len(axes),k
    row['features']={x:dict(value={'Y':'yes','N':'no','?':'unknown'}[y],reason='Not established by inspected material' if y=='?' else row['basis']) for x,y in zip(axes,s)}
    if a:
        row['fresh_sha256']=src[k]['sha256']
        assert src[k]['status']==200
    matrix.append(row)
assert len(set(x['canonical'] for x in matrix))==len(matrix)
assert len(set(re.sub('[^a-z0-9]','',x['title'].lower()) for x in matrix))==len(matrix)
assert len(set(x['id'] for x in matrix))==len(matrix)
second=json.loads((p/'first/output/second.json').read_text())
with (p/'first/output/evidence.tsv').open() as f:
    pins={v['record']:v for v in csv.DictReader(f,delimiter='\t')}
with (p/'challenge.tsv').open() as f:
    for a in csv.DictReader(f,delimiter='\t'):
        k=a['id']
        original=next(r for r in second['sources'] if r['id']==k)
        flags=a['flags'].replace(' ','')
        assert len(flags)==11
        row={key:original[key] for key in ['id','title','year','url']}
        row.update(sha256=pins[k]['sha256'],origin='independent challenge',review='challenge',publication='arXiv preprint, venue unchecked',
                   locator=a['locator'],basis=a['basis'],methods='reviewer passages, runtime unknown')
        row['features']={x:dict(value={'Y':'yes','N':'no','?':'unknown'}[y],reason='Not established by inspected material' if y=='?' else a['basis']) for x,y in zip(axes,flags)}
        matrix.append(row)
assert len({x['url'].split('/')[-1].split('v')[0] for x in matrix if 'arxiv.org' in x['url']})==sum('arxiv.org' in x['url'] for x in matrix)
emit('matrix.json',matrix)
emit('counts.json',dict(inherited=len(old),by_depth=dict(Counter(r['depth'] for r in old)),facet=sum(r['H5']=='facet' for r in old),reopened=len(notes)-1,added=1,reviewed=len(notes),challenge_new=7,screen_only=69,all_facets=sum(all(x['features'][a]['value']=='yes' for a in axes[:-1]) for x in matrix)))
