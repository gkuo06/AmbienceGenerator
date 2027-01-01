"""Second-machine launcher. Standard Python 3.11+, no installation beyond project dependencies."""
import argparse
import time
from pathlib import Path
import subprocess
import sys
import json
import os
import hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'phase2b3d1'))
from power import history

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DIST=ROOT/'dist'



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
    p.add_argument('destination',nargs='?',type=Path,default=Path.home()/'WinterCafe-Work'/('Runtime-3F-'+str(time.time_ns())),help='New local directory, outside Git and OneDrive')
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
        if len(evidence['conditions'])!=24 or {r['power'] for r in evidence['conditions'].values()}!={'Online'}:
            raise SystemExit('Power or standby changed. Inspect power.json and preserve the raw runs before retesting on AC.')
    if opts.suite=='quick':
        run('smoke','ABCDE',1,10000)
    if opts.suite in ('primary','all'):
        run('primary','ABCDE',3,60000)
    if opts.suite in ('diagnostics','all'):
        run('boot','AB',3,0,'--startup')
        for tag,size,ms in [('720','1280x720',10000),('1080','1920x1080',12000)]:
            run(tag,'ABCDE',2,ms,'--size='+size)
        run('1440','BCU',2,10000,'--seat','--size=2560x1440')
        run('trace','B',2,60000,'--walk','--late-trace')
        run('repeat','B',1,10000,'--lifecycle')
        run('native','B',1,12000,'--hidden')
        run('endurance','D',30,60000,'--soak')
    print('Independent report:',report(folder))


def processor(folder, trial):
    """Use only recorded hardware. Earlier timed files shadowed the CPU field with CDP data."""
    cpu=trial['cpu']
    if isinstance(cpu,dict):
        startup=json.loads((folder/'boot/B-1-fresh.json').read_bytes())
        for key in ('productionHash','system','logicalCores','ram','browser','commit'):
            if startup[key]!=trial[key]:
                raise ValueError(f'Mismatched hardware evidence: {key}')
        cpu=startup['cpu']
    if not isinstance(cpu,str) or not cpu.strip():
        raise ValueError('Missing CPU model')
    return cpu


def main_duty(trial):
    # Preserve the original observations on disk.
    return trial.get('mainThread',trial['cpu'])['mainDutyPct']


def report(folder,output=None):
    records=[]
    for tag in ['smoke','primary','720','1080','1440','trace']:
        for path in sorted((folder/tag).glob('*-*-*.json')):
            data=json.loads(path.read_bytes())
            if 'benchmark' not in data:
                continue
            b=data['benchmark']
            i=data['info']
            records.append(dict(group=tag,name=path.stem,source=data['commit'],dirty=data['sourceDirty'],
                production=data['productionHash'],art=data['assetVersion'],hardware=dict(cpu=processor(folder,data),
                gpu=i['gpu'],browser=data['browser'],api=i['hardware'],compression=i['inventory']['extensions'],
                power=data['powerSupply'],plan=data['power']),preset=i['quality'],viewport=data['size'],
                dpr=i['dpr'],initialBuffer=i['buffer'],finalBuffer=[b['width'],b['height']],
                decisions=data['end']['runtime']['changes'],seatedRate=b['seatedRate'],duration=b['elapsedMs'],
                fps=b['fps'],frameMs=b['frameMs'],gpuMs=b['gpuMs'],cpuMs=b['cpuMs'],
                mainDutyPct=main_duty(data),gpuMsPerSecond=data['gpuMsPerSecond'],
                calls=b['drawCalls'],triangles=b['triangles'],textures=b['textures'],geometry=b['geometries'],
                estimatedTextureBytes=i['inventory']['bytes'],transfer=i['bodyBytes'],sha256=sha(path)))
    output=output or folder/'qualification.json'
    def data(name):
        return json.loads((folder/name).read_bytes()) if (folder/name).exists() else None
    with output.open('x',encoding='utf8') as dest:
        json.dump(dict(schema=1,phase='2B.3F',display=data('display.json'),build=data('build.json'),
            power=data('power.json'),trials=records),dest,indent=2)
    return output


if __name__=='__main__':
    main()
