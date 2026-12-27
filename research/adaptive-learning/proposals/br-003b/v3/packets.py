"""Write a fresh, minimal packet per role. Never copy the author directory."""
from pathlib import Path
import hashlib, json, sys
root = Path(__file__).resolve().parents[1]
law=(root/'PROTOCOL.md').read_text().split('## Measurements')[0]
law=law[law.index('## Population'):]
rules=(root/'DECISION-RULES.md').read_text().split('## Hand check')[0]
extras=(root/'PROTOCOL.md').read_text().split('## Measurements')[1].split('Reference calculations')[0]
extras+= (root/'PROTOCOL.md').read_text().split('## Access and transfer checks')[1]
config=json.loads((root/'analysis/design.json').read_text())
stats=(root/'STATISTICAL-PLAN.md').read_text().replace('analysis/design.json','assumptions.json')
roles={
'R1': 'Derive estimator, intervals, joint decision, positive and informative-null sample sizes, missing sensitivity and budget independently with your own code. Check mutual compatibility, controls, mathematical restrictions, missing specifications and the most likely spurious result.',
'R2': 'Try to reject the protocol before launch. Check identification, RQ11, cues, selection, leaks, causal alternatives, diagnostics, closest prior work and limits. Give a cheap counterexample for a misleading positive or negative and minimal repair. Check S64 S71 S72 S26 S10 against primary sources, versions and public code.',
'R3': 'Derive optimal forecasts and expected losses from full and shortened information, simple rules, minimal statistic, position dependence and shortcut. Give exact derivation, small check and second numerical path. Separate theory from unknown behavior.',
'H5': 'Freeze your own search plan first. Seek the strongest published example of spontaneous preservation of incompatible explanations before discriminative evidence, later revision and dependence of the forecast on note content. Seek partial matches and indirect prompting. Check originals, appendices, prompts and code. Give locators and search limits. Try to defeat novelty.'}
common="""Work only inside the assigned directory. No Git, other reports, author outcomes, communication with reviewers, delegation, commits, sending materials, paid services, inference, experimental models, agents as subjects, pilots, final evaluation data or locked seeds. Public research queries only for literature review. Write in English under output/. Record visible inputs, method, uncertainty and falsifiers. Freeze results and artifacts with UTC and SHA256 before any comparison. Local CPU only, 420 s/script, label synthetic examples and use development seeds only. No behavioral measurements."""
def issue(dest):
    for role,task in roles.items():
        files={'TASK.md':task+'\n\n'+common+'\n'}
        if role!='H5':
            files['law.md']=law
        if role in ('R1','R2'):
            files.update({'rules.md':rules,'diagnostics.md':'# Measurements'+extras})
            for name in ['PROMPTS.md','OBSERVATIONS.md','RUBRIC.md','interface/C.json','interface/D.json','interface/CD.diff']:
                files[name]=(root/name).read_text()
        if role=='R1':
            files['assumptions.json']=json.dumps(config,indent=2)+'\n'
            files['statistics.md']=stats+'\nBudget assumptions: prices USD per million input, cached input and output. Core C+D. Expanded adds A,B (+80 input per request), whole and key clone pairs and four playback slots on both paths (+512 input per playback request). 20% reserve except hard cap. 16 parallel families, illustrative 4500 RPM, 900000 TPM. Price at pilot ×2 and derived joint and null screens.\n'
        if role=='R2':
            files['question.md']='Does discretionary persistent storage improve selective updating under neutral instructions at identical history and limits? Compare availability, use, influence and learning.'
        if role in ('R2','H5'):
            files['bibliography.json']=(root/'REVIEW/science/bibliography.json').read_text()
        if role=='H5':
            files['brief.json']=(root/'h5-review/brief.json').read_text()
        folder=dest/role
        folder.mkdir(parents=True)
        (folder/'output').mkdir()
        for name,body in files.items():
            (folder/name).parent.mkdir(exist_ok=True)
            (folder/name).write_text(body)
        manifest=''.join(f'{hashlib.sha256(b.encode()).hexdigest()}  {name}\n' for name,b in sorted(files.items()))
        (folder/'SHA256SUMS').write_text(manifest)
        print(role, hashlib.sha256(manifest.encode()).hexdigest())
if __name__=='__main__':
    issue(Path(sys.argv[1]))
