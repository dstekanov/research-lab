"""Crosswalk source rows and inspect the original gate vectors without changing the draws."""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
area = here.parents[1]
design = area / 'proposals/br-003b'
patch = here.parent / 'h5c-prior-art'
sys.path.insert(0, str(design / 'v3'))
import power
import numpy as np


def load(path):
    return json.loads(path.read_bytes())


def emit(name, data):
    file = here / (name + '.json')
    out = json.dumps(data, indent=2, ensure_ascii=False) + '\n'
    if '--check' in sys.argv:
        assert file.read_text() == out
    else:
        file.write_text(out)


works = {}
for matrix, path in [('parent', area / 'experiments/br-003a/EVIDENCE-MATRIX.json'),
                     ('v2', design / 'EVIDENCE-MATRIX.json'), ('H5', design / 'h5-review/matrix.json'),
                     ('patch', patch / 'evidence.json')]:
    for x in load(path):
        url = x['url']
        key = re.sub(r'v\d+$', '', url) if 'arxiv.org/' in url else url
        row = works.setdefault(key, dict(work_id=f'W{len(works)+1:03}', canonical=key,
                                        title=x.get('title', x.get('work')), evidence={}))
        assert matrix not in row['evidence']
        fields = 'id key identifier url sha256 locator location verification depth review methods publication publication_type boundary'
        row['evidence'][matrix] = {k:x[k] for k in fields.split() if k in x}
for row in works.values():
    sources = row['evidence']
    row['resolution'] = 'Keep separate source pins and depth. Match by work, never by local ID.'
    row['explicit_methods_results'] = any(
        'methods and results' in (s.get('verification','') + s.get('depth','')) for s in sources.values())
    if 'Lead' == sources.get('patch',{}).get('key'):
        row['resolution'] = 'Workshop lead only. No paper verified.'
search = load(patch/'search.json')
print(len(search['queries']),len(search['hits']), Counter(tuple(w['evidence']) for w in works.values()))
print(len(works),sum(w['explicit_methods_results'] for w in works.values()))
emit('works',list(works.values()))


def record(frame, event, arg):
    if frame.f_code.co_name == 'decision' and event == 'return':
        f = frame.f_locals
        passed = np.column_stack([f['tests'], f['safe'], f['read']])
        labels = 'gain P I S O severe read'.split()
        failed = Counter(' '.join(k for k, ok in zip(labels, r) if not ok) or 'passed' for r in passed)
        assert failed['passed'] == round(arg['pass_rate']*power.R)
        output.append(dict(cell=arg, failures=dict(sorted(failed.items()))))
    return record


output = []
sys.setprofile(record)
power.simulate(4,'half',1920,w=.5)
power.simulate(5,'idealized',1920)
power.simulate(9,'universal',1920,u=1)
power.simulate(100,'C1',1920,loss='C')
sys.setprofile(None)
for item in output:
    cell = item['cell']
    path = design/'v3/tables'/('failures.csv' if cell['scenario']=='C1' else 'policies.csv')
    row, = [r for r in csv.DictReader(path.read_text().splitlines())
            if all(str(cell[k])==r[k] for k in ('scenario','n','mode'))]
    for k, v in cell.items():
        if str(v) != row[k]:
            assert abs(float(row[k])-v)<1e-10
    print(cell['scenario'],cell['mode'],item['failures'])
emit('gates',output)
