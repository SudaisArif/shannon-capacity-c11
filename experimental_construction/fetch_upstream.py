"""Fetch the pinned public C7 certificate for local reproduction.

Third-party material is kept in an ignored directory, not redistributed as
project-authored source. HTTPS certificate validation remains enabled.
"""
from pathlib import Path
import hashlib,json,subprocess

HERE=Path(__file__).resolve().parent
manifest=json.loads((HERE/'upstream_manifest.json').read_text())
base='https://raw.githubusercontent.com/'+manifest['repository']+'/'+manifest['commit']+'/'+manifest['subdirectory']+'/'
for name,expected in manifest['files'].items():
    path=HERE/'upstream_laverdi'/name
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==expected:
        print('Verified existing',name)
        continue
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.download')
    subprocess.run(['curl','--fail','--location','--silent','--show-error',
                    '--max-time','60',base+name,'--output',str(tmp)],check=True)
    actual=hashlib.sha256(tmp.read_bytes()).hexdigest()
    if actual!=expected:
        tmp.unlink()
        raise RuntimeError('SHA-256 mismatch: '+name)
    tmp.replace(path)
    print('Downloaded and verified',name)
