"""Pin the input chain, validate the derived bundle and account for real browser texture bindings."""
from pathlib import Path
import json
import sys
from copy import deepcopy
import gzip
from collections import Counter
from summarize import table

sys.dont_write_bytecode=True
from inventory import sha, read, validate, inventory, PUBLIC, ROOT, ART

E=ROOT/'artifacts/phase2b3e'
SCENE='blender/authored/phase2b3e/Winter-Cafe-2B3E-r2.blend'
GROUP=PUBLIC/'assets/hearth/phase2b3e/v1'


def validate_release():
    assert validate()==read(ART/'release.json')
    catalog=read(ROOT/'scripts/handoff/approved.json')['assets']
    source=read(E/'reference/edition.json')
    assert sha(ROOT/SCENE)==catalog[SCENE]==source['sha256']
    assert len(list(GROUP.glob('*.ktx2')))==2
    assert len(list(GROUP.glob('*.webp')))==4
    inputs=['blender/source-assets/phase2b3b/merino.jpg','blender/source-assets/phase2b3a/dark_wood_diff_2k.jpg',
            'blender/authored/phase2b3c/Winter-Cafe-2B3C.blend',SCENE]
    for name in inputs:
        assert sha(ROOT/name)==catalog[name]
    fireplace=PUBLIC/'assets/fireplace/fireplace-v1.glb'
    assert sha(fireplace)==read(ROOT/'src/world/logs.json')['source']
    files=[*sorted(GROUP.glob('*')),ROOT/'src/world/logs.json',fireplace]
    for file in files:
        if file.is_relative_to(PUBLIC):
            assert sha(file)==sha(ROOT/'dist'/file.relative_to(PUBLIC))
    assert not any(f.suffix in {'.blend','.blend1','.py','.zip','.pdf'} for f in (ROOT/'dist').rglob('*'))
    for path in (ROOT/'dist/assets').glob('*.js'):
        contents=path.read_bytes().lower()
        assert b'onedrive' not in contents and b'c:/development' not in contents and b'c:\\\\development' not in contents
    data=json.loads(gzip.decompress((E/'release/surfaces.json.gz').read_bytes()))
    meshes={s['id']:dict(vertices=len(s['points']),triangles=len(s['indices'])//3,parts=dict(Counter(p['name'] for p in s['spans'])))
            for s in data['shapes'] if not s['id'].startswith('Runtime_') and s['id']!='floor'}
    return dict(schema=1,phase='2B.3E',source=source['source'],protected={n:catalog[n] for n in inputs},
                retained={'shared':'artifacts/phase2b3d1/release.json','placement':'artifacts/phase2b3d1/physical/validated/placement.json'},
                authorship={'merino':'Original 3B knot field by project, blender/phase2b3b/weaver.py. Resampled into matching 3E KTX2 and WebP.',
                'salon, cut, veneer':'Poly Haven dark_wood, CC0, https://polyhaven.com/a/dark_wood . Local 3A input, procedural grain placement, bevels and finish by project.',
                'logs':'Rigid transforms on existing model and baked maps. Project 2B.2, CC0 Poly Haven bark and wood. See PHASE2B2.md.',
                'other':'Original parametric meshes, original title and Canvas ornament, shaders and material recipes. No new external artwork or typeface files.'},
                files={p.relative_to(ROOT).as_posix():dict(sha256=sha(p),bytes=p.stat().st_size) for p in files},
                meshes=meshes,otherGeometry={'flameBatch':72,'vapour':2},instrumentation='Triangle counts for new static batches before culling. Fire and vapour are separate transparent meshes.')


def textures(k,info):
    local=deepcopy(info)
    custom={}
    for tex in local['inventory']['maps']:
        if tex['name'].startswith('Salon / '):
            tile=tex['name'].split(' / ')[1]
            name={'field':'merino','boards':'salon','wood':'veneer','cut':'cut'}[tile]
            tex['name']=name+('.webp' if tex['format']=='RGBA8' else '.ktx2')
            custom[tex['key']]=dict(field='Woven field',wood='Walnut veneer and joinery',boards='Herringbone walnut',cut='Tangent slopes RG, roughness B')[tile]
        elif tex['name'].startswith('Les neiges'):
            custom[tex['key']]='Original gilt binding on generated cloth'
            # Supply a zero-byte generated entry to the earlier ledger adapter.
            local['resources'].append(dict(name='canvas/cover.canvas',bytes=0))
            tex['name']='cover.canvas'
    for row in inventory('E',local):
        row['variant']=k
        if row['textureId'] in custom:
            row['purpose']=custom[row['textureId']]
        if k in ('C','D') and row['purpose']=='Hearth rug':
            row['purpose']='Fallback rug in empty batch, conservatively counted'
        yield row


def run():
    release=validate_release()
    record=E/'release.json'
    if '--record' in sys.argv:
        with record.open('x',encoding='utf8') as f:
            json.dump(release,f,indent=2)
            f.write('\n')
    assert read(record)==release
    all_rows=[]
    for k in 'BCD':
        data=read(E/'qualified/primary'/f'{k}-D-1.json')['info']
        rows=list(textures(k,data))
        assert sum(row['estimatedBytes'] for row in rows)==data['inventory']['bytes']
        print(k,len(rows),data['inventory']['bytes'])
        all_rows.extend(rows)
    if '--record' in sys.argv:table(E/'textures.csv',all_rows)
    print('Verified retained release, original art and new runtime files',len(release['files']))


if __name__=='__main__':run()
