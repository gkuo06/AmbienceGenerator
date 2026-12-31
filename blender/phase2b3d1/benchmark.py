"""Second-machine launcher. Standard Python 3.11+, no installation beyond project dependencies."""
import argparse
from pathlib import Path
import subprocess
import sys
import json
import os
import hashlib
from power import history

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DIST=ROOT/'dist'
RELEASE=DIST/'assets/hearth/phase2b3d1/v1'


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def display():
    ps=('Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion,'
        'CurrentHorizontalResolution,CurrentVerticalResolution,CurrentRefreshRate | ConvertTo-Json -Compress')
    result=subprocess.run(['powershell.exe','-NoProfile','-Command',ps],capture_output=True,text=True,
                          errors='replace',timeout=30)
    return json.loads(result.stdout) if result.returncode==0 and result.stdout.strip() else None


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path,help='New local directory, outside Git and OneDrive')
    p.add_argument('--suite', choices=['primary','diagnostics','all','quick'],default='primary')
    opts=p.parse_args()
    folder=opts.destination.resolve()
    if sys.platform!='win32':
        p.error('The invisible D3D11 harness requires Windows')
    if (folder.is_relative_to(ROOT) or any(part.lower().startswith('onedrive') for part in folder.parts)
            or any(folder.is_relative_to(Path(v).resolve()) for k,v in os.environ.items() if k.lower().startswith('onedrive') and v)):
        p.error('Use a separate, local, unsynchronized directory')
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'display.json').write_text(json.dumps(display(),indent=2)+'\n',encoding='utf8')
    subprocess.run(['npm.cmd','run','build'],cwd=ROOT,check=True)
    inputs={str(f.relative_to(DIST).as_posix()):sha(f) for f in DIST.rglob('*') if f.is_file()}
    assert 'assets/hearth/phase2b3d1/v1/lighting/fen.png' in inputs
    (folder/'build.json').write_text(json.dumps(inputs,indent=2)+'\n')
    def run(tag,variants,rounds,ms,*flags):
        job=[sys.executable,'-B',str(HERE/'background.py'),str(DIST),str(folder/tag),variants,str(rounds),str(ms),*flags]
        if tag!='primary':
            subprocess.run(job,cwd=ROOT,check=True)
            return
        log=folder/'primary.log'
        with log.open('xb') as capture:
            subprocess.run(job,cwd=ROOT,stdout=capture,stderr=subprocess.STDOUT,check=True)
        evidence=history(folder/tag,log)
        (folder/'power.json').write_text(json.dumps(evidence,indent=2)+'\n')
        if len(evidence['conditions'])!=36 or {r['power'] for r in evidence['conditions'].values()}!={'Online'}:
            raise SystemExit('Power or standby changed. Inspect power.json and preserve the raw runs before retesting on AC.')
    if opts.suite=='quick':
        run('smoke','ADE',1,10000,'--trials')
    if opts.suite in ('primary','all'):
        run('primary','ABCDHE',3,60000,'--trials')
        subprocess.run([sys.executable,'-B',str(HERE/'summarize.py'),str(folder/'primary'),str(folder/'benchmark.json')],cwd=ROOT,check=True)
    if opts.suite in ('diagnostics','all'):
        diagnostics(run,folder)


def diagnostics(run,folder):
    # One new browser per cold navigation. No global driver or OS cache deletion.
    for v in 'ACDHEB':
        run('cold',v,0,60000,'--cold',*(['--supports'] if v=='E' else []))
    run('trace','C',2,60000,'--trials','--walk','--trace')
    run('still-trace','A',2,60000,'--trials','--seat','--late-trace')
    subprocess.run([sys.executable,'-B',str(HERE/'timeline.py'),str(folder)],cwd=ROOT,check=True)
    for size in ('1280x720','1920x1080'):
        run(size,'CDE',1,12000,'--size='+size)
    run('1080-check','EDC',1,30000,'--trials','--size=1920x1080')
    run('uncapped','CE',1,15000,'--trials','--seat','--uncapped')
    run('endurance','E',15,60000,'--soak')


if __name__=='__main__':
    main()
