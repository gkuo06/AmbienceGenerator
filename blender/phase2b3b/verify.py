"""Compare two reopened Blender files. No render, no save and no model edits."""
from pathlib import Path
import sys,os,math,collections,array
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from preflight import *

def fixed(s):
    fingerprint=hashlib.sha256()
    checked=set()
    names=['Architecture','Mezzanine','Authored_Fireplace','Exterior','Atelier | Library','Atelier | Parquet','Atelier | Twilight','Atelier | Picture lights']
    for key in names:
        c=bpy.data.collections.get(key)
        if c is None:continue
        for o in sorted(c.objects,key=lambda o:o.name):
            if o.type!='MESH':continue
            checked.add(o.name)
            m=o.data
            a=array.array('f',[0])*(3*len(m.vertices))
            b=array.array('i',[0])*len(m.loops)
            m.vertices.foreach_get('co',a)
            m.loops.foreach_get('vertex_index',b)
            fingerprint.update(a.tobytes()+b.tobytes())
            fingerprint.update(json.dumps([o.name,[list(r) for r in o.matrix_world],o.hide_render,
                                          [slot.material.name if slot.material else None for slot in o.material_slots]]).encode())
    assert len(checked)>6200,len(checked)
    return len(checked),fingerprint.hexdigest()

def contacts(s):
    def low(o):
        return o.location.z + min(v.co.z*o.scale.z for v in o.data.vertices)
    expected=[]
    for x in (-1.705,2.155):
        for y in (-2.8,.5):
            expected.extend([(x+a*.5625,y+b*.735,0) for a in (-1,1) for b in (-1,1)])
    expected.extend([(-4.733,-4.35+a*.70,0) for a in (-1,1)])
    expected.extend([(x+a*.96,6.01,3.3) for x in [2.75,-.95,-4.65] for a in (-1,1)])
    def compare(actual,expected):
        assert len(actual)==len(expected)
        return max(min(math.dist(pt,target) for target in actual) for pt in expected)
    seats=[o for o in s.objects if o.name.startswith('Chair ') and o.type=='MESH' and o.data.name.startswith('3B / No.')]
    arm=list(bpy.data.collections['3B | 01  Hearth seating'].objects)
    tables=list(bpy.data.collections['3B | 03  Tables and pedestals'].objects)
    tops=[(x,y,.80) for x in [-1.705,2.155] for y in [-2.8,.5]]+[(-4.733,-4.35,.80),(0,4.12,.555)]
    tops.extend([(x,6.01,4.1) for x in (2.75,-.95,-4.65)])
    errors=dict(chairAnchor=compare([tuple(o.location) for o in seats],expected),
                feet=max(abs(low(o)-o.location.z) for o in seats+tables),
                lounge=compare([(o.location.x,o.location.y,low(o)) for o in arm],
                               [(-1.73,3.45,.028),(1.73,3.45,.028)]),
                tops=compare([(o.location.x,o.location.y,o.location.z+max(v.co.z for v in o.data.vertices)) for o in tables],tops))
    assert max(errors.values())<1e-5,errors
    return errors

def signature(meshes):
    """Compare geometry, placement, UVs and material slots across two builds."""
    digest=hashlib.sha256()
    for m in sorted(meshes,key=lambda v:v.name):
        digest.update(json.dumps([m.name,[mat.name for mat in m.materials]]).encode())
        for items,prop,dim,fmt in [(m.vertices,'co',3,'f'),(m.loops,'vertex_index',1,'i'),
                                   (m.uv_layers.active.data,'uv',2,'f'),(m.polygons,'material_index',1,'i')]:
            data=array.array(fmt,[0])*(len(items)*dim)
            items.foreach_get(prop,data)
            digest.update(data.tobytes())
    for col in sorted(bpy.data.collections['3B | The furnished cafe'].children,key=lambda v:v.name):
        for o in sorted(col.objects,key=lambda v:v.name):
            digest.update(json.dumps([col.name,o.name,o.data.name,[list(v) for v in o.matrix_world]]).encode())
    return digest.hexdigest()

def validate():
    tag=os.getenv('CAFE_3B_COPY','')
    if tag and not tag.isalnum():raise ValueError(tag)
    dest=AUTH/tag if tag else OUT
    edition=AUTH/tag/'Winter-Cafe-2B3B.blend'
    info=read(dest/'build.json')
    manifest=read(OUT/'asset-manifest.v1.json')
    for p,h in manifest['base'].items():assert sha(ROOT/p)==h,p
    for rec in manifest['inputs']:assert sha(ROOT/rec['file'])==rec['sha256']
    assert sha(edition)==info['editionSHA256']
    bpy.ops.wm.open_mainfile(filepath=str(MASTER))
    before=capture(bpy.context.scene)
    fixedA=fixed(bpy.context.scene)
    assets=set(packed().values())
    bpy.ops.wm.open_mainfile(filepath=str(edition))
    s=bpy.context.scene
    assert check(s) and capture(s)==before
    assert fixed(s)==fixedA
    assert s.camera.name=='Camera_A' and (s.render.resolution_x,s.render.resolution_y)==(1920,1080)
    assert not bpy.data.libraries
    images=packed()
    assets.update(i['sha256'] for i in manifest['inputs'] if i['file'].endswith(('.jpg','.png')))
    assert set(images.values())==assets
    missing=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
    assert not missing,missing
    def tris(m):
        return len(m.loops)-2*len(m.polygons)
    unique=set()
    census={}
    for c in bpy.data.collections['3B | The furnished cafe'].children:
        meshes=[o.data for o in c.objects if o.type=='MESH']
        unique.update(meshes)
        census[c.name]=dict(placements=len(meshes),meshes=len(set(meshes)),triangles=sum(map(tris,meshes)))
    books=[o for o in s.objects if o.type=='MESH' and o.data.name.startswith('3B / Binding ')]
    arrangements=collections.Counter(o.name.split('.')[0] for o in books)
    assert len(books)>900 and len(set(o.data for o in books))==48
    body=dict(version=manifest['version'],master=edition.name,sha256=sha(edition),bytes=edition.stat().st_size,
              sourceSHA256=sha(MASTER),engine=s.render.engine,look=s.view_settings.look,active=s.camera.name,
              cameraErrors=check(s),preservedCameras=sorted(before['cameras']),detailCameras=sum(o.type=='CAMERA' and o.name.startswith('Study ') for o in s.objects),
              colorAndLightRigEqual=True,lights=sum(not v[4] for v in before['lights'].values()),
              fixedMeshes=fixedA[0],fixedDigest=fixedA[1],packed=len(assets),externalImages=missing,libraryLinks=len(bpy.data.libraries),
              chairAndTableErrorsMetres=contacts(s),editionMeshes=len(unique),rawTriangles=sum(map(tris,unique)),
              placedTriangles=sum(c['triangles'] for c in census.values()),groups=census,
              bindings=len({o.data for o in books}),books=len(books),arrangements=dict(arrangements),
              authoredDigest=signature(unique))
    save(dest/'master-check.json',body)
    print('Reopen, geometry, contacts, camera and image checks passed',body['books'],body['fixedMeshes'])
validate()
