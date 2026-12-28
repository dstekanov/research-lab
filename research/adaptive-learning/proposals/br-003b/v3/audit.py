"""Independent local supplement to release.py. Print, never suppress, all matching strings by blob and line."""
from pathlib import Path
import re,subprocess,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[5]/'research-pipeline'))
import release
release.inspect_links()
def git(*args):
    return subprocess.check_output(['git',*args],cwd=release.ROOT)
sensitive=re.compile(r'(?i)/(?:Us'+'ers|home)/[^/\\s|]+/|-----BEGIN [A-Z ]*PRIV'+'ATE KEY-----'
    r'|gh[pousr]_[A-Za-z0-9]{25}|sk-[A-Za-z0-9_-]{24}|ADL_[BG]_\d'
    r'|[\w.-]+@(?!example\.(?:org|com)\b)[\w.-]+\.[a-z]{2,}|\bBearer [A-Za-z0-9._-]{24}')
forbidden=re.compile(r'(^|/)(\.local|inputs|threads|work|exports|setup-local|\.env|\.venv)(/|$)|\.(mat|zip|stderr|stdout|log|cookies|pyc|pem|key)$')
blobs=set()
matches=[]
for rev in git('rev-list','HEAD').splitlines():
    for row in git('ls-tree','-r',rev.decode()).decode().splitlines():
        info,name=row.split('\t',1)
        mode,kind,sha=info.split()
        assert mode in ('100644','100755') and kind=='blob' and not forbidden.search(name),name
        if sha in blobs:continue
        blobs.add(sha)
        data=git('cat-file','blob',sha)
        if name.endswith('.png'):
            assert data.startswith(b'\x89PNG\r\n\x1a\n')
            continue
        for i,line in enumerate(data.decode().splitlines(),1):
            if sensitive.search(line):
                print('REVIEW',sha,name,i)
                matches.append((sha,i))
print('Inspected',len(blobs),'unique blobs')
assert matches==[('ee511e603a590cab6c5b81bcf8d3199008e80f85',41)],matches
