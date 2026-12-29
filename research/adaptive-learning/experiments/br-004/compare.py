"""Compare only after the methods check is sealed."""
import json
import sys
from pathlib import Path

def read(name):
    return json.loads((Path(sys.argv[1])/name).read_bytes())

a = read('audit.json')
x = read('results.json')
assert a['distinct'] == [x[k]['n'] for k in ('formation','safeguards','impossible')]
assert a['comments'] == [x[k]['vendor_header'] for k in ('formation','safeguards')]
assert a['change_cue'] == x['formation']['refresh']
assert a['overlaps'] == sorted(x['schedule']['10']['pair_overlap'])
assert a['models'].keys() == x['models'].keys()
for model,v in x['models'].items():
    d = a['models'][model]
    assert d['deltas'] == [v[k] for k in ('note_none','transcript_none','note_transcript')]
    assert d['notes'] == [v['A3_note'][k] for k in ('1','5','10','15')]
    assert d['sizes'] == [v['denominators'][k] for k in ('none','transcript','note')]
    assert v['k10_difference_A3_A2'] == 0
print('Exact agreement on checked design counts and printed arithmetic only.')
