"""Replay both reviews with the repository's read-only RP-16 contract."""
import sys,json
from pathlib import Path
from evidence import matrix,emit,p,second
sys.path.insert(0,str(p.parents[4]/'research-pipeline'))
from novelty import assess
from novelty.review import challenge,brief
r=json.loads((p/'brief.json').read_text())
study=r['study']
study.update(comparisons={},claims={},rubric={})
r.update(sources=[],challenges=[],searches=[],gaps=[
    'OpenReview access incomplete and forward coverage partial.',
    'Exact neutral runtime prompts, unpublished equivalents and transfer are unresolved.'])
scope={
 'N02':('different','unknown','same','unknown','Attribute extraction and scored versions','Partial observation memory and QA'),
 'S67':('different','unknown','same','different','Epistemic tree and evidence prompts','Scientific discovery with verification ablations'),
 'EVO':('different','unknown','same','different','Falsifiable world model and experiments','Task success after rule validation'),
 'S25':('unknown','unknown','unknown','different','Shared workspace and reminder control','Coordination under partitioned evidence'),
 'S10':('different','unknown','unknown','different','Ordered retrieval playback','Action replay under fixed retrieved content'),
 'S24':('different','unknown','unknown','unknown','Task-free cycle notes','Descriptive autonomous activity')}
for k,(*relations,method,evaluation) in scope.items():
    v=next(x for x in matrix if x['id']==k)
    loc=v['locator']
    src={key:v[key] for key in ['id','title','url','year']}
    src.update(access='primary',finding=v['basis'],comparisons={})
    for key,rel in zip(r['facets'],relations):
        src['comparisons'][key]=dict(relation=rel,locator=loc,reason=v['basis'] if rel!='unknown' else 'This full contrast could not be verified in the inspected configuration.')
    r['sources'].append(src)
    study['comparisons'][k]={}
    for axis,summary in dict(method=method,evaluation=evaluation,findings=v['basis']).items():
        study['comparisons'][k][axis]=dict(summary=summary,locator=loc,relation='different' if axis!='findings' else 'unknown',reason='No H5 behavior measured here.' if axis=='findings' else 'Distinct task or intervention as described.')
r['searches']=[dict(date='2026-12-27',index='arXiv originals and public code',query='Targeted access and intervention checks from v2 and Belief Memory citation search',status='limited',limits='Six comparators within the longer matrix. See SEARCH-LOG.',records=list(scope))]
study['claims']['managed']=dict(statement='No predecessor has maintained and updated multiple candidates.',evidence=[dict(source=v['id'],locator=v['comparisons']['revision']['locator'],reason=v['finding'],stance='contradicts') for v in r['sources'][:2]])
study['rubric']['Novel']=dict(judgment='challenged',reason='Explicit scaffolds already manage alternatives.',claims=['managed'])
r['challenges']=[dict(source='N02',facet='content',objection='Top-only versus multiple retention may already address broad content dependence. Exact spontaneous paired counterfactual remains unverified.',resolution=None)]
emit('packet.json',r)
emit('rp16-brief.json',brief(r))
report=challenge(r,second)
assert report['original']['decision']=='BLOCKED'
emit('rp16-result.json',dict(first=assess(r)['decision'],second=assess(second)['decision'],
    digests=[report[k]['input_sha256'] for k in ['original','second']],differences=report['disagreements'],
    changes=sorted(report['review_changes']),blockers=report['original']['blockers']))
