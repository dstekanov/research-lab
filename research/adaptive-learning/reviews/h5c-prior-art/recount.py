"""Read previously published aggregate inputs, using Python 3. No network or inference."""
from collections import Counter, defaultdict
import csv
import hashlib
import io
from pathlib import Path
import sys
from zipfile import ZipFile

archive = Path(sys.argv[1])
expected = '6f68d68c442cae71b42a75019505f32c11a67b52fd28fa2c689a72fb856d4919'
if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
    raise ValueError('Unexpected archive digest')
member = 'research/experiments/formal/R31_content_confirmation_20260927/analysis/continuations.csv'
tally = defaultdict(Counter)
keys = set()
with ZipFile(archive) as z, z.open(member) as src:
    for r in csv.DictReader(io.TextIOWrapper(src, encoding='utf-8-sig')):
        m, t, b = r['model'], r['task'], r['branch']
        key = m,t,b,r['repeat']
        if key in keys or r['success'] not in ('0','1'):
            raise ValueError(key)
        keys.add(key)
        tally[m,t,b][int(r['success'])] += 1
models, tasks, branches = [sorted(set(k[i] for k in keys)) for i in range(3)]
assert (len(keys),len(models),len(tasks),len(branches)) == (4096,2,128,8)
print('model,branch,tasks,continuations,successes,loss_vs_sham_pp,lower_tasks,tied_tasks,higher_tasks')
for m in models:
    for b in branches:
        assert all(sum(tally[m,t,b].values()) == 2 for t in tasks)
        wins = sum(tally[m,t,b][1] for t in tasks)
        diff = [tally[m,t,'sham'][1] - tally[m,t,b][1] for t in tasks]
        print(m,b,len(tasks),2*len(tasks),wins,format(50*sum(diff)/len(tasks),'.5f'),
              sum(d>0 for d in diff),diff.count(0),sum(d<0 for d in diff),sep=',')
