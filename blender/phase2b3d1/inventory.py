"""One row per live texture source and upload configuration. Decode payloads and VRAM are separate."""
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter
import struct
import sys

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'artifacts/phase2b3d1'
PUBLIC=ROOT/'public'
BASE=PUBLIC/'assets/hearth/phase2b3d/v2'
RELEASE=PUBLIC/'assets/hearth/phase2b3d1/v1'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def glb(path):
    data=path.read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+size])
    return {img['name']:(img['mimeType'],doc['bufferViews'][img['bufferView']]['byteLength'],
                         path.relative_to(PUBLIC).as_posix()) for img in doc.get('images',[])}


def validate():
    hashes=read(ROOT/'scripts/handoff/approved.json')['assets']
    pins=read(BASE/'inventory.json')
    for key in [*pins['inputs'],'blender/source-assets/phase2b3a/print0.jpg',
                'blender/authored/phase2b3c/Winter-Cafe-2B3C.blend']:
        assert sha(ROOT/key)==hashes[key]
    for name,meta in pins['files'].items():
        assert sha(BASE/name)==meta['sha256']
    for name,meta in read(RELEASE/'extension/placements.json')['files'].items():
        assert sha(RELEASE/'extension'/name)==meta['sha256']
    assert not glb(RELEASE/'pair.glb') and not glb(RELEASE/'extension/east.glb')
    files={f.relative_to(PUBLIC).as_posix():dict(bytes=f.stat().st_size,sha256=sha(f))
           for f in sorted(RELEASE.rglob('*')) if f.is_file()}
    for p in ['pair.glb','lighting/fen.png','lighting/indirect.png','silk.webp','extension/east.glb',
              'extension/east.png','extension/fen-contact.png','oak.ktx2','normal.ktx2','finish.ktx2']:
        assert (RELEASE/p).is_file(),p
    return dict(source=pins['master'],inputs={**pins['inputs'],'blender/source-assets/phase2b3a/print0.jpg':
                hashes['blender/source-assets/phase2b3a/print0.jpg']},contact=pins['files']['contact.png'],files=files)


def canvas(m):
    w,h=m['width'],m['height']
    if w==1024:
        return {1024:'Parquet',512:'Interior print or sign',128:'Street or shop sign'}[h]
    if w==512:
        if len(m['refs'])>1:return 'Shared wood grain'
        return 'Street paving' if 'Lambert' in m['refs'][0] else 'Hearth rug'
    if w==256:
        return 'Plaster and stone' if len(m['refs'])>1 else 'Window lights'
    return {64:'Radial contact',32:'Snow point'}[w]


def inventory(tag,info):
    resources={r['name'].rsplit('/',1)[-1]:r for r in info['resources']}
    atlas=info['inventory']
    names={}
    if tag in 'DHE':
        ext='.ktx2' if info['hearth']['loading']['codec']=='ktx2' else '.webp'
        for slot,name in [('map','oak'),('normalMap','normal'),('roughnessMap','finish')]:
            names[atlas['parts'][0]['bindings'][slot]]=name+ext
    images={**glb(PUBLIC/'assets/fireplace/fireplace-v1.glb'),**glb(BASE/'salon.glb')}
    purposes={'map':'sRGB base color','emissiveMap':'Parchment emission','normalMap':'Tangent-space surface detail',
              'roughnessMap':'Linear roughness G and metalness B','alphaMap':'Placement contact shadow',
              'lightMap':'Linear irradiance RGB, visibility A','aoMap':'Shared fireplace occlusion'}
    dup=Counter(t['image'] for t in atlas['maps'])
    for m in atlas['maps']:
        name=names.get(m['key'],m['name'])
        role=m['refs'][0].split('/')[-1]
        purpose=purposes[role]
        if name in images:
            fmt,size,source=images[name]
        elif name in resources:
            item=resources[name]
            fmt,size,source=name.split('.')[-1],item['bytes'],item['name']
        elif name=='generated':
            fmt,size,source='canvas',0,'Local procedural'
            purpose=canvas(m)
            name=purpose+' '+str(m['key'])
        else:
            raise ValueError((tag,name))
        fmtGPU=m['format']
        if m['space']=='srgb':
            fmtGPU='SRGB8_ALPHA8' if fmtGPU=='RGBA8' else str(fmtGPU)+' sRGB'
        yield dict(variant=tag,name=name,purpose=purpose,width=m['width'],height=m['height'],
                   storage=fmt,gpu=fmtGPU,colorSpace=m['space'],mipLevels=m['levels'],
                   estimatedBytes=m['bytes'],encodedBytes=size,source=source,
                   bindings=' | '.join(m['refs']),imageId=m['image'],textureId=m['key'],
                   sameImageAllocations=dup[m['image']],useCount=len(m['refs']),
                   reuse='shared' if len(m['refs'])>1 else 'placement' if role in ('lightMap','alphaMap') else 'single binding')


if __name__=='__main__':
    release=validate()
    if '--record' in sys.argv:
        with (ART/'release.json').open('x',encoding='utf8') as f:
            json.dump(release,f,indent=2)
            f.write('\n')
        with (ART/'textures.csv').open('x',newline='',encoding='utf8') as f:
            rows=[]
            for tag in 'ABCDHE':
                trial=read(ART/'primary'/f'{tag}-D-1.json')
                items=list(inventory(tag,trial['info']))
                assert sum(r['estimatedBytes'] for r in items)==trial['info']['inventory']['bytes']
                rows+=items
            writer=csv.DictWriter(f,fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    else:
        assert read(ART/'release.json')==release,'Derived release changed'
    print('Verified',len(release['files']),'derived files and pinned artistic inputs')
