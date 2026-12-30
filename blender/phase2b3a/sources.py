from pathlib import Path
import json, hashlib, subprocess
root=Path(__file__).resolve().parents[2]
out=root/'artifacts/phase2b3a'
def fetch(url,path=None):
    data=subprocess.check_output(['curl.exe','-fsSL','--retry','3',url])
    if path:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    return data
sources=json.loads((root/'artifacts/phase2b2/external-sources.json').read_text(encoding='utf-8-sig'))
for r in sources:
    p=root/'.local/recover/blender/authored/phase2b2/sources'/r['file']
    assert hashlib.sha256(p.read_bytes() if p.exists() else fetch(r['url'],p)).hexdigest()==r['sha256']
for asset in ['dark_wood','plastered_wall_02']:
    meta=json.loads(fetch('https://api.polyhaven.com/files/'+asset))
    info=json.loads(fetch('https://api.polyhaven.com/info/'+asset))
    for k in ['Diffuse','Rough','nor_gl']:
        f=meta[k]['2k']['jpg']
        p=root/'blender/source-assets/phase2b3a'/Path(f['url']).name
        data=p.read_bytes() if p.exists() else fetch(f['url'],p)
        assert hashlib.md5(data).hexdigest()==f['md5']
        sources.append(dict(asset=asset,author=info.get('authors'),map=k,url=f['url'],file=p.name,sha256=hashlib.sha256(data).hexdigest(),license='CC0-1.0',source='https://polyhaven.com/a/'+asset))
        (out/'sources.json').write_text(json.dumps(sources,indent=2))
        print(p,flush=True)
