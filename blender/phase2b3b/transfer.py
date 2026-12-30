"""Verify, restore free source files, or make a self-contained offline handoff."""
import hashlib, json, shutil, sys, zipfile
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlparse

R=Path(__file__).resolve().parents[2]
E=R/'artifacts/phase2b3b'
D=R/'blender/authored/phase2b3b'
assets=json.loads((E/'asset-manifest.v1.json').read_text(encoding='utf8'))
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inputs(restore=False):
    wanted=dict(assets['base'])
    for f in assets['inputs']:
        path=R/f['file']
        if not path.exists() and restore and 'url' in f:
            u=urlparse(f['url'])
            assert (u.scheme,u.hostname)==('https','dl.polyhaven.org')
            with urlopen(f['url'],timeout=120) as response:raw=response.read()
            assert hashlib.sha256(raw).hexdigest()==f['sha256']
            path.parent.mkdir(exist_ok=True,parents=True)
            with path.open('xb') as stream:stream.write(raw)
        wanted[f['file']]=f['sha256']
    missing=[p for p,h in wanted.items() if not (R/p).is_file() or digest(R/p)!=h]
    if missing:raise RuntimeError('Sync missing or changed files from backup: '+str(missing))
    print(len(wanted),'files match the manifest')
    return [R/p for p in wanted]
def project():
    paths=inputs()
    paths.extend(p for p in Path(__file__).parent.glob('*') if p.is_file())
    paths.extend(R/'artifacts/phase2b3a'/p for p in ['master-check.json','final.json','prints.json','sources.json','comparison.json'])
    return paths
def package():
    paths=project()
    paths.extend([D/'Winter-Cafe-2B3B.blend',R/'output/pdf/Winter-Cafe-Technical-Audit-Phase-2B.3B.pdf',R/'PHASE2B3B.md'])
    paths.extend(p for p in E.rglob('*') if p.is_file() and p.name!='handoff.json')
    files=sorted(set(paths))
    dest=D/'Winter-Cafe-2B3B-handoff.zip'
    with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as f:
        for p in files:f.write(p,p.relative_to(R))
    with zipfile.ZipFile(dest) as f:
        for p in files:
            with f.open(p.relative_to(R).as_posix()) as item:
                assert hashlib.file_digest(item,'sha256').hexdigest()==digest(p),p
        data=dict(archive=dest.name,bytes=dest.stat().st_size,sha256=digest(dest),verifiedMembers=len(f.namelist()))
        print(data)
        (E/'handoff.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
def isolated():
    path=R/'.local/3b-isolated'
    path.mkdir(parents=True,exist_ok=False)
    for p in project()+[E/'asset-manifest.v1.json']:
        dest=path/p.relative_to(R)
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(p,dest)
    print('Isolated source tree ready at',path)
def compare():
    copy=R/'.local/3b-isolated/artifacts/phase2b3b/master-check.json'
    a,b=[json.loads(p.read_text(encoding='utf8')) for p in [E/'master-check.json',copy]]
    keys=[k for k in a if k not in ('sha256','bytes')]
    assert all(a[k]==b[k] for k in keys)
    data=dict(machine='Same local host, separate root and Blender process',matched=keys,
              first=a['sha256'],rebuilt=b['sha256'],geometry=a['authoredDigest'],
              scope='Mesh positions, UVs, topology, material slots, placements and verification statistics. File bytes and render pixels may vary.')
    (E/'rebuild-check.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print('Verified',len(keys),'checks, geometry signature',data['geometry'])
if __name__=='__main__':
    command=sys.argv[1] if len(sys.argv)>1 else 'check'
    if command=='package':package()
    elif command=='isolated':isolated()
    elif command=='compare':compare()
    elif command in ('check','fetch'):inputs(command=='fetch')
    else:raise ValueError(command)
