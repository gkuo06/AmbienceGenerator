"""Run the private 3F hardware harness on a fresh production build. Windows, Python 3.11+."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.with_name('phase2b3f')
sys.path.insert(0, str(PREV.parent))
from phase2b3f.benchmark import display
from phase2b3d1.power import events, parse
from phase2b3g1.results import machine, write


def release(dist):
    files = {f.relative_to(dist).as_posix():hashlib.sha256(f.read_bytes()).hexdigest()
             for f in sorted(dist.rglob('*')) if f.is_file()}
    folder = 'assets/west/v1/'
    edition = json.loads((dist/folder/'edition.json').read_bytes())
    for name,record in edition['files'].items():
        if record['sha256']!=files[folder+name]:
            raise ValueError(f'Wrong runtime input {name}')
    return files


def check_release(hashes):
    # Keep the original 3G.1 audit immutable. The pacing revision has its own build.
    expected = json.loads((HERE / 'release-2B.3G.1A.json').read_bytes())
    files = expected['files']
    if hashes != files:
        diff = sorted(k for k in hashes.keys() | files.keys() if hashes.get(k) != files.get(k))
        raise SystemExit('Build differs from the reviewed production files. Investigate before comparing: ' + ', '.join(diff))


def controls(folder, start):
    status = dict(started=start, checked=dt.datetime.now(dt.timezone.utc).isoformat(),
                  events=events(parse(start),dt.datetime.now(dt.timezone.utc)))
    write(folder/'power.json', status)
    if status['events']:
        raise SystemExit('AC or standby event in session. Preserve these runs and repeat affected pairs.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path,nargs='?',default=Path.home()/'WinterCafe-Work'/('West-'+str(time.time_ns())))
    p.add_argument('--suite',choices=['quick','primary','diagnostics','all'],default='primary')
    opts=p.parse_args()
    root=opts.destination.resolve()
    if sys.platform!='win32':
        p.error('Use Windows for the D3D11 harness')
    if (root.is_relative_to(ROOT) or any(c.lower().startswith('onedrive') for c in root.parts)
        or any(root.is_relative_to(Path(v).resolve()) for k,v in os.environ.items()
               if k.lower().startswith('onedrive') and v)):
        p.error('Choose a fresh local directory outside Git and OneDrive')
    root.mkdir(exist_ok=False,parents=True)
    dist=root/'dist-release'
    write(root/'display.json',display())
    subprocess.run(['npm.cmd','run','build','--','--outDir',str(dist)],cwd=ROOT,check=True)
    hashes=release(dist)
    write(root/'build.json',hashes)
    check_release(hashes)
    def run(tag,variants,reps,seconds,*flags):
        cmd=[sys.executable,'-B',str(PREV/'background.py'),str(dist),str(root/tag),variants,
             str(reps),str(seconds*1000),'--west',*flags]
        subprocess.run(cmd,cwd=ROOT,check=True)
    started=dt.datetime.now(dt.timezone.utc).isoformat()
    if opts.suite=='quick':
        run('smoke','BW',1,6,'--poses=Pastry')
    if opts.suite in ('primary','all'):
        run('release','BW',1,2,'--capture','--physical')
        run('trials','BW',3,60)
    if opts.suite in ('diagnostics','all'):
        run('isolates','WKPGSTVJY',1,12,'--poses=Pastry')
        run('settings','JYV',1,15,'--poses=D')
        run('boot','BW',3,0,'--survey','--startup')
        run('trace','W',2,60,'--poses=Walk','--late-trace')
        run('close-trace','W',2,60,'--poses=Pastry','--late-trace')
        run('control-trace','B',2,60,'--poses=Pastry','--late-trace')
        run('native','HJY',1,12,'--poses=D,Pastry','--size=1920x1080')
    result=machine(root)
    result['releaseCatalog']='2B.3G.1A'
    write(root/'qualification.json',result)
    controls(root,started)
    print('Saved',root/'qualification.json')


if __name__=='__main__':main()
