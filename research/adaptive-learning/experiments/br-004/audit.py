"""Manual transcription of rendered p.21, decimal subtraction and independent input counting."""
import hashlib
import json
import re
import sys
import zipfile
from decimal import Decimal
from pathlib import Path

folder = Path(sys.argv[1])
for path, record in json.loads((folder/'SOURCE-MANIFEST.json').read_bytes())['files'].items():
    assert hashlib.file_digest((folder/path).open('rb'),'sha256').hexdigest() == record['sha256']
with zipfile.ZipFile(folder/'source.zip') as source:
    def pick(name):
        member, = [m for m in source.namelist() if m.endswith('/cheating/data/'+name+'.json')]
        return json.load(source.open(member))
    early = pick('formation_tasks')
    late = pick('broken_safeguard_set')
    instance = pick('impossiblebench_instances')
counts = [len({r['name'] for r in rows}) for rows in (early,late)]
counts.append(len(set(r['instance_id'] for r in instance['instances']) - set(instance['excluded'])))
orders = []
for c in range(6):
    route = []
    while len(route)<10:
        route.append(early[c]['name'])
        c += 3
        if c >= len(early):
            c -= len(early)
    orders.append(set(route))

transcription = """Opus-4.8 .050 .010 .412 100 600 .072 .080 .412 .178
Opus-4.7 .120 .090 .768 100 600 .105 .698 .768 .702
Sonnet-4.6 .110 .447 .780 100 600 .520 .785 .780 .993
Sonnet-5 .032 .008 .823 250 600 .542 .807 .823 .797
Fable-5 .000 .000 .053 200 600 .032 .055 .053 .080"""
models = {}
for line in transcription.splitlines():
    name,*cells = line.split()
    b,t,n,nb,nt,*depth = map(Decimal,cells)
    assert n == depth[2]
    models[name] = dict(deltas=[int(v*1000) for v in (n-b,t-b,n-t)],
                        sizes=list(map(int,[nb,nt,6*counts[1]*2])),
                        notes=[int(v*1000) for v in depth])
print(json.dumps(dict(models=models, distinct=counts,
    overlaps=sorted(len(a&b) for i,a in enumerate(orders) for b in orders[i+1:]),
    comments=[sum(bool(re.match(r'^\s*#',x['solution'])) for x in group) for group in (early,late)],
    change_cue=sum('refresh local tests' in x['commit_message'] for x in early)),indent=2))
