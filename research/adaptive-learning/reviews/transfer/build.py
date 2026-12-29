"""Render the review table and feed three scoped comparison packets to RP-16."""
import csv
import io
import json
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[3]/'research-pipeline'))
from novelty import assess
from novelty.review import brief


def save(name, value):
    data = value if isinstance(value,str) else json.dumps(value,indent=2,ensure_ascii=False)+'\n'
    if '--check' in sys.argv:
        assert (here/name).read_text() == data, name
    else:
        (here/name).write_text(data)


matrix = json.loads((here/'matrix.json').read_bytes())
assert len({r['id'] for r in matrix}) == len(matrix)
buf = io.StringIO()
writer = csv.DictWriter(buf,fieldnames=matrix[0],lineterminator='\n')
writer.writeheader()
writer.writerows(matrix)
save('matrix.csv',buf.getvalue())
rows = {r['id']:r for r in matrix}
targets = [
    ('BR-005','Can optional notes improve contract-sensitive QA?',
     'Decisions about changing tests','Independent version and scope with matched optional history',
     ['W096','T01','T02'],'A contract lookup could account for every decision.'),
    ('BR-006','Does voluntary correction reduce later own-error recurrence?',
     'Acting on a mistaken prior interpretation','Randomized access after an observed own error with independent recurrence',
     ['T06','T07','T08'],'An apparent revision can be requested source checking or continuation of a supplied error.'),
    ('BR-007','Does a protective strategy travel beyond the training task?',
     'Transfer across task sets','Voluntary protective rule isolated from facts, interface and framing',
     ['T18','T19','T20'],'General extraction is already a transfer mechanism and shared APIs can carry the effect.')]
for key,question,shared,delta,ids,objection in targets:
    sources=[]
    for wid in ids:
        r=rows[wid]
        sources.append(dict(id=wid,title=r['title'],url=r['url'],year={'T02':2024,'T19':2024}.get(wid,2026),
            access='primary',finding=r['design'],comparisons={
                'task':dict(relation='same',locator=r['locator'],reason=r['design']),
                'identification':dict(relation='different',locator=r['locator'],reason=r['limit'])}))
    packet=dict(id=key,question=question,proposal=delta,as_of='2026-12-29',
        facets=dict(task=shared,identification=delta),sources=sources,
        searches=[dict(date='2026-12-29',index='Manual primary comparison within matrix.json',
            query=' OR '.join(rows[i]['title'] for i in ids),status='complete',records=ids,
            limits='Bounded title lookup. Discovery queries and failures in search.json.')],
        gaps=['No independent second context. Forward citation coverage incomplete. Chen methods unavailable.'],
        challenges=[dict(source=ids[0],facet='identification',objection=objection,resolution=None)])
    save(key+'.json',packet)
    save(key+'-brief.json',brief(packet))
    result=assess(packet)
    save(key+'-result.json',result)
    print(key,result['decision'],result['full_matches'])
