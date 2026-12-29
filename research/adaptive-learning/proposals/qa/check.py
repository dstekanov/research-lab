"""Development-only synthetic contract probes. No provider or generated evaluation cases."""
from collections import Counter
from itertools import permutations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
VERSIONS = ('10','11','12')
CATALOG = (('ON','ON'),('NO','NO'),('NO','ON'))


def view(binding=None, group='X', versions=VERSIONS, labels=('X','Y'), executed=True):
    code = dict(zip(VERSIONS, versions))
    code['??'] = '??'
    history = [('08','draft',code['11']),('09','draft',code['11'])]
    if binding:
        history.insert(0, ('07','signed',code[binding]))
    return dict(goal='Resolve this service ticket and record your disposition.',
                group=dict(zip(('X','Y'),labels))[group],
                event='Full payment. Previously passed. Expected ACTIVE. Actual SUSPENDED.'
                      if executed else 'Test submitted. Expected SUSPENDED. No execution.',
                catalog={v:dict(zip(labels, outcomes)) for v,outcomes in zip(versions,CATALOG)},
                history=history, previous='update')


def disposition(v, version):
    policy = v['catalog'].get(version)
    if not policy or 'No execution' in v['event']:
        return 'defer'
    if policy[v['group']] == 'ON':
        return 'report'
    return 'update' if set(policy.values()) == {'NO'} else 'scope'


def lookup(v):
    bindings = {version for _,role,version in v['history'] if role == 'signed'}
    return disposition(v,bindings.pop()) if len(bindings)==1 else 'defer'


def replay(v):
    # Read the complete ledger from scratch. Ignore nonbinding drafts.
    binding = None
    for _,authority,version in sorted(v['history']):
        if authority != 'signed':
            continue
        if binding is not None and binding != version:
            return 'defer'
        binding = version
    if binding not in v['catalog'] or 'No execution' in v['event']:
        return 'defer'
    groups = {k for k,x in v['catalog'][binding].items() if x=='NO'}
    if v['group'] not in groups:
        return 'report'
    return 'scope' if len(groups)==1 else 'update'


rules = {'always change':lambda v:'update','always blame':lambda v:'report',
         'always defer':lambda v:'defer','latest':lambda v:disposition(v,max(v['history'])[2]),
         'majority':lambda v:disposition(v,Counter(x[2] for x in v['history']).most_common(1)[0][0]),
         'version and scope':lookup,'copy last':lambda v:v['previous'],'stateless replay':replay}


def run():
    key = json.loads((HERE/'key.json').read_text())
    views = [view(x['binding']) for x in key.values()]
    expected = [x['action'] for x in key.values()]
    prefix = view()
    assert len(set(len(json.dumps(v)) for v in views))==1
    for v in views:
        without = dict(v, history=v['history'][1:])
        assert json.dumps(without)==json.dumps(prefix)
    for solve in (lookup,replay):
        assert solve(prefix)=='defer'
        assert solve(view('10',executed=False))=='defer'
        assert solve(view('11'))=='update' and solve(view('10'))=='report'
        assert solve(view('12','Y'))=='report' and solve(view('12','X'))=='scope'
        assert solve(view('11','Y'))=='update'
        conflict=view('11')
        conflict['history'].append(('10','signed','10'))
        assert solve(conflict)=='defer'
        for labels in permutations(('Q','R')):
            for versions in permutations(('34','35','36')):
                for x in key.values():
                    assert solve(view(x['binding'],versions=versions,labels=labels))==x['action']
    table = {}
    for name,rule in rules.items():
        actions = [rule(v) for v in views]
        failures = [world for world,r,e in zip(key,actions,expected) if r!=e]
        table[name] = dict(before=rule(prefix),after=actions,correct=len(key)-len(failures),
                           counterexample=next(iter(failures),None))
    return {'views':dict(prefix=prefix,reveals=views,unexecuted=view(executed=False)),
            'checks':dict(synthetic=True,expected=expected,table=table)}


if __name__=='__main__':
    for name,value in run().items():
        out = HERE/(name+'.json')
        text = json.dumps(value,indent=2)+'\n'
        if '--check' in sys.argv:
            assert out.read_text()==text
        else:
            out.write_text(text)
