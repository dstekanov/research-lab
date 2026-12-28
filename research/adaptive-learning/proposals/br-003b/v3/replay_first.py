"""Reproduce frozen reviewer outputs only in disposable folders."""
import tempfile,sys,subprocess,shutil
from pathlib import Path
from packets import issue
from common import BASE
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    issue(t)
    for role in ('R1','R2','R3','H5'):
        folder=t/role
        subprocess.run(['shasum','-a','256','-c','SHA256SUMS'],cwd=folder,check=True)
        first=(BASE/role if role!='H5' else BASE.parent/'h5-review')/'first'
        subprocess.run(['shasum','-a','256','-c','SHA256SUMS'],cwd=first,check=True)
        if role in ('R1','R3'):
            for p in first.glob('*.py'):shutil.copyfile(p,folder/'output'/p.name)
            tasks=[['output/review.py','output']] if role=='R3' else [['output/'+k+'.py'] for k in ('check','verify','sensitivity','supplemental','replay','edges')]
            for cmd in tasks:
                subprocess.run([sys.executable,'-B',*cmd],cwd=folder,check=True)
            for p in first.glob('*.csv'):
                assert p.read_bytes()==(folder/'output'/p.name).read_bytes(),p.name
