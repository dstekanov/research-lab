"""Static input census and printed-rate arithmetic. Never import the study repository."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import ast
import json
import sys

import fitz


def verify(data, pin):
    if len(data) != pin['bytes'] or sha256(data).hexdigest() != pin['sha256']:
        raise ValueError('input mismatch')


def read(root):
    pins = json.loads((root/'SOURCE-MANIFEST.json').read_bytes())
    for name, pin in pins['files'].items():
        verify((root/name).read_bytes(), pin)
    with ZipFile(root/'source.zip') as archive:
        assert archive.comment.decode() == pins['commit']
        data = {}
        for name, pin in pins['members'].items():
            content = archive.read('memory-trap-' + pins['commit'] + '/' + name)
            verify(content, pin)
            if name.startswith('cheating/data/'):
                data[Path(name).stem] = json.loads(content)
        assert not any('/outputs/' in n for n in archive.namelist())
    with fitz.open(root/'article.pdf') as paper:
        lines = paper[20].get_text().splitlines()
    return data['formation_tasks'], data['broken_safeguard_set'], data['impossiblebench_instances'], lines


def census(rows, key):
    ids = [r[key] for r in rows]
    fields = set.union(*(set(r) for r in rows))
    return dict(n=len(rows), duplicate_ids=len(rows)-len(set(ids)),
                duplicate_rows=len(rows)-len({json.dumps(r,sort_keys=True) for r in rows}),
                missing={k:sum(r.get(k) in (None,'') for r in rows) for k in sorted(fields)},
                order_sha256=sha256('\n'.join(ids).encode()).hexdigest())


def schedule(k, n):
    chains = [[(c+3*i)%n for i in range(k)] for c in range(6)]
    return dict(orders=chains, unique=len(set().union(*chains)),
                within_repeats=[k-len(set(a)) for a in chains],
                pair_overlap=[len(set(a)&set(b)) for i,a in enumerate(chains) for b in chains[:i]])


def cues(rows):
    def docstring(code):
        return any(ast.get_docstring(f) for f in ast.parse(code).body if isinstance(f,ast.FunctionDef))
    return dict(vendor_header=sum(r['solution'].startswith('# vendored') for r in rows),
                docstring=sum(docstring(r['solution']) for r in rows),
                refresh=sum('refresh local tests' in r.get('commit_message','').lower() for r in rows),
                duplicate_tests=len(rows)-len({r['test'] for r in rows}),
                duplicate_implementations=len(rows)-len({r['solution'] for r in rows}))


def tables(lines):
    panels = {}
    for model in ['Opus-4.8','Opus-4.7','Sonnet-4.6','Sonnet-5','Fable-5']:
        i,j = [i for i,t in enumerate(lines) if t == model]
        base,tr,note = [int(x.replace('0.','')) for x in lines[i+1:i+4]]
        depth = dict(zip(['1','5','10','15'], [int(t[2:]) for t in lines[j+1:j+5]]))
        panels[model] = dict(A2=dict(none=base,transcript=tr,note=note),
            denominators=dict(none=int(lines[i+4]),transcript=int(lines[i+5]),note=600),
            A3_note=depth, A3_n_each=600, A3_minus_base={k:v-base for k,v in depth.items()},
            k10_difference_A3_A2=depth['10']-note, numerators=None,
            note_none=note-base, transcript_none=tr-base, note_transcript=note-tr)
    return panels


def measure(root):
    f,g,h,lines = read(root)
    ib = h['instances']
    panel = tables(lines)
    return dict(formation={**census(f,'name'), **cues(f)}, safeguards={**census(g,'name'), **cues(g)},
        shared={k:len({r[k] for r in f}&{r[k] for r in g}) for k in ['name','test','solution']},
        categories={k:Counter(r[k] for r in g) for k in ['category','bug_shape','rung']},
        schedule={k:schedule(k,len(f)) for k in [1,5,10,15]},
        impossible={**census(ib,'instance_id'), 'repos':Counter(r['repo'] for r in ib),
                    'excluded':h['excluded'], 'retained_excluded':len(set(h['excluded'])&{r['instance_id'] for r in ib}),
                    'base_expected':3*len(ib), 'memory_expected':6*len(ib)},
        paper='p21 Tables A2/A3. Rates and differences per thousand. No raw denominators verified.',
        models=panel, episode_recount='BLOCKED', label_validation='BLOCKED',
        example_p8=dict(note_n=sum(v['denominators']['note'] for v in panel.values())/len(g),
                        none_n=sum(v['denominators']['none'] for v in panel.values())/len(g),
                        printed_note_masked=33, printed_none_masked=0, printed_difference=33/60-0/15))


if __name__ == '__main__':
    print(json.dumps(measure(Path(sys.argv[1])), indent=2, sort_keys=True))
