"""Offline integrity gate. Standard Python 3.11+, no Blender process or network access."""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EDITIONS = ROOT/'public/assets/hearth/phase2b3d'
SOURCE = 'blender/authored/phase2b3c/Winter-Cafe-2B3C.blend'


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def inspect(folder,full,edition='v2'):
    inv = read(EDITIONS/edition/'inventory.json')
    assert read(folder/'inventory.json')==inv,'Inventory differs from '+edition
    auth = read(ROOT/'scripts/handoff/approved.json')['assets']
    assert len(inv['inputs'])==7
    for path,h in {SOURCE:inv['master'],**inv['inputs']}.items():
        assert auth[path]==h,path
        if full:
            assert sha(ROOT/path)==h,path
    assert set(inv['files'])=={'salon.glb','indirect.png','contact.png'}
    for name,meta in inv['files'].items():
        f = folder/name
        assert sha(f)==meta['sha256'] and f.stat().st_size==meta['bytes'],f
        if f.suffix=='.png':
            head = f.read_bytes()[:26]
            sz = 768 if name=='indirect.png' else 192
            assert head[:8]==b'\x89PNG\r\n\x1a\n'
            assert struct.unpack_from('>II',head,16)==(sz,sz) and head[24]==8
            assert head[25]==(6 if name=='indirect.png' else 0)
    glb = (folder/'salon.glb').read_bytes()
    magic,version,total,size,chunk = struct.unpack_from('<4sIIII',glb)
    assert (magic,version,total,chunk)==(b'glTF',2,len(glb),0x4e4f534a)
    doc = json.loads(glb[20:20+size])
    n,kind = struct.unpack_from('<II',glb,20+size)
    data = memoryview(glb)[28+size:]
    assert kind==0x004e4942 and len(data)==n and doc['buffers']==[dict(byteLength=n)]
    assert [v['name'] for v in doc['nodes']]==['Fauteuil','Rayon']
    assert doc['scenes']==[dict(nodes=[0,1])] and len(doc['meshes'])==2
    assert len(doc['materials'])==1 and len(doc['textures'])==len(doc['images'])==4
    assert not any(k in doc for k in ('animations','cameras','skins'))
    def span(i):
        buf = doc['bufferViews'][i]
        offset = buf['byteOffset']
        end = offset+buf['byteLength']
        assert 0<=offset<end<=n and offset%4==0
        return data[offset:end]
    for image in doc['images']:
        assert image['mimeType']=='image/webp' and 'uri' not in image
        assert span(image['bufferView'])[8:12]==b'WEBP'
    def unpack(i,fmt):
        accessor = doc['accessors'][i]
        values = list(struct.iter_unpack('<'+fmt,span(accessor['bufferView'])))
        assert len(values)==accessor['count']
        return values
    for mesh in doc['meshes']:
        primitive, = mesh['primitives']
        attrs = primitive['attributes']
        assert primitive['material']==0 and set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','TEXCOORD_1'}
        record = inv['meshes'][mesh['name']]
        pos = unpack(attrs['POSITION'],'fff')
        norm = unpack(attrs['NORMAL'],'fff')
        assert len(pos)==len(norm)==record['vertices']
        assert all(abs(math.hypot(*v)-1)<1e-4 for v in norm)
        for k,axis in enumerate(zip(*pos)):
            assert all(map(math.isfinite,axis))
            assert abs(min(axis)-record['min'][k])<1e-5 and abs(max(axis)-record['max'][k])<1e-5
        for uv in ('TEXCOORD_0','TEXCOORD_1'):
            assert doc['accessors'][attrs[uv]]['normalized'] and len(unpack(attrs[uv],'HH'))==len(pos)
        if edition=='v2' and mesh['name']=='Rayon':
            lamp = inv['shelfLamp']
            # glTF is Y up, looking north toward -Z. No ledge may project into the aisle.
            assert max(p[2] for p in pos)<-5.37
            assert min(lamp['leftClearance'],lamp['rightClearance'])>.028
            assert lamp['headroom']>.17 and lamp['footSetback']>.03
            assert math.isclose(lamp['shelfTop'],lamp['footBottom'],abs_tol=1e-6)
            # Test the actual exported vertices inside the gap between the book runs.
            cx,cy,_ = lamp['light']
            column = [(x,y,z) for x,y,z in pos if abs(x-cx)<.1 and abs(z+cy)<.1
                      and 1.24<y<1.70]
            assert column and abs(min(p[1] for p in column)-lamp['shelfTop'])<1e-6
            assert abs(max(p[1] for p in column)-lamp['shelfTop']-lamp['height'])<1e-6
            assert abs(max(abs(p[0]-cx) for p in column)*2-lamp['shadeWidth'])<1e-6
        idx = unpack(primitive['indices'],'H')
        assert len(idx)==record['triangles']*3 and max(idx)[0]<len(pos)
    return dict(edition='2B.3D/'+edition,runtimeFiles=3,meshes=2,materials=1,protectedCatalogEntries=8,
                triangles=sum(r['triangles'] for r in inv['meshes'].values()),readProtectedFiles=full)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--full',action='store_true')
    parser.add_argument('--edition',choices=['v1','v2'],default='v2')
    parser.add_argument('--compare',type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Run without -O so the integrity checks are active.')
    print(json.dumps(inspect(args.compare or EDITIONS/args.edition,args.full,args.edition),indent=2))
