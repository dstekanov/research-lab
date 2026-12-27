"""Build two self-contained, outcome-stripped review directories."""
import hashlib
import json
from pathlib import Path
import sys

base = Path(__file__).resolve().parents[1]


def build(check):
    for role in ('statistics','science'):
        out = base/'REVIEW'/role
        names = ['PLAN.md','PROTOCOL.md','DECISION-RULES.md','PROMPTS.md','RUBRIC.md',
                 'OBSERVATIONS.md','interface/C.json','interface/D.json','interface/CD.diff']
        files = {p:(base/p).read_bytes() for p in names}
        if role == 'statistics':
            obj = json.loads((base/'analysis/design.json').read_text())
            for key in ['tariffs','budgets','usage']:
                del obj[key]
            files['assumptions.json']=(json.dumps(obj,indent=2)+'\n').encode()
            note = (base/'STATISTICAL-PLAN.md').read_text().split('* The usage tuples')[0]
            note = note.replace('analysis/design.json','assumptions.json').replace(
                ' and counts affordable under the four budgets','')
            files['STATISTICS.md']=note.encode()
            task = """Read [the statistical assumptions](STATISTICS.md). Derive the signed nulls and bounded inversions independently. Compute joint 80% and 90% grid sizes and mean widths for the three dispersion levels. Find the required precision to exclude useful gain when the mean is zero. Check nominal coverage, dependence, missing bounds, severe-event treatment, the analytic ceiling, and an alternative test. Use synthetic mathematical contrasts only. Reject if a boundary can cause false advance above .025, the unit is wrong, the screen cannot be reproduced or the distribution makes a planning target implausible. Report numeric discrepancies before interpretation."""
        else:
            refs = json.loads((base/'EVIDENCE-MATRIX.json').read_text())
            refs = [{k:r[k] for k in ['id','title','year','url','sha256','locator']} for r in refs]
            files['bibliography.json']=(json.dumps(refs,indent=2,ensure_ascii=False)+'\n').encode()
            sources = json.loads((base/'SOURCES.json').read_text())
            sources = [r for r in sources if 'openai.com' not in r['url']]
            files['sources.json']=(json.dumps(sources,indent=2)+'\n').encode()
            task = """Use the [source locations](bibliography.json) and [retrieval pins](sources.json). Public primary links require internet access. No copyrighted full texts are included. Check H1 and attempt to find a direct match for each secondary claim. Inspect supporting passages in the strongest counterexamples and report DOI, version, page, code or prompt. Audit every message and the hidden event law. Demonstrate a competing simple policy and challenge non-use, cueing, transfer, scope, opportunity denominators and the independent unit. Reject if controls leak the answer, evidence is unequal, a direct precedent eliminates the intended contribution, or the interpretation depends on an unobservable state."""
        files['README.md']=("""# Independent review requested · blank packet

Start with [the candidate plan](PLAN.md), [design](PROTOCOL.md), [decision rules](DECISION-RULES.md) and [schema](OBSERVATIONS.md). No permission to run models, generate evaluation worlds, contact others or conduct an experiment. Verify SHA256SUMS. Work outside the author checkout. Complete [the form](FORM.md) before seeing any author assessment. Preserve it under a new name, timestamp and hash the response.

"""+task+'\n').encode()
        files['FORM.md']=b"""# Independent response form (unfilled)

Reviewer and UTC

Materials and digest verified

Previous exposure, authorship, access to repository, conflicts and limits to independence

Independent derivations or primary passage checks

Strongest counterexample and expected falsifier

For each objection give severity, locator, consequence, remedy, validation and unresolved risk

Disposition (accept for further design review, revise or reject) and reasons

Signed output location, date and digest held separately by coordinator
"""
        files['SHA256SUMS']=''.join(f'{hashlib.sha256(b).hexdigest()}  {p}\n' for p,b in sorted(files.items())).encode()
        for name,data in files.items():
            if check:
                assert (out/name).read_bytes()==data, name
            else:
                (out/name).parent.mkdir(exist_ok=True,parents=True)
                (out/name).write_bytes(data)
        assert {str(p.relative_to(out)) for p in out.rglob('*') if p.is_file()} == set(files)


if __name__=='__main__':
    build('--check' in sys.argv)
