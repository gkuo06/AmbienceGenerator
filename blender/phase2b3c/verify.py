"""Read-only reopen check of the complete inheritance and the 3C additions."""
from pathlib import Path
from collections import Counter
import sys, hashlib, json, array, bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from comptoir import MASTER,OLD,ROOT,OUT,PRIOR,read,write,sha,capture,check
from atelier import SOURCE

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()

def geometry(objects):
    result=hashlib.sha256()
    def push(v):result.update(json.dumps(v,ensure_ascii=False).encode())
    for mesh in sorted({o.data for o in objects},key=lambda x:x.name):
        push([mesh.name,[m.name if m else None for m in mesh.materials]])
        def prop(source,key,width,t):
            a=array.array(t,[0])*(width*len(source))
            source.foreach_get(key,a)
            result.update(a.tobytes())
        prop(mesh.vertices,'co',3,'f')
        prop(mesh.loops,'vertex_index',1,'i')
        prop(mesh.polygons,'material_index',1,'i')
        for uv in mesh.uv_layers:prop(uv.data,'uv',2,'f')
    for o in sorted(objects,key=lambda x:x.name):
        push([o.name,o.data.name,[list(r) for r in o.matrix_world]])
    return result.hexdigest()

def stats(objects):
    meshes=Counter(o.data for o in objects)
    def tri(m):return len(m.loops)-2*len(m.polygons)
    return dict(placements=len(objects),meshes=len(meshes),
                materials=len({s for m in meshes for s in m.materials if s}),
                uniqueTriangles=sum(tri(m) for m in meshes),
                placedTriangles=sum(n*tri(m) for m,n in meshes.items()))

def images():
    result={}
    for im in bpy.data.images:
        if im.source!='FILE':continue
        assert im.packed_file and min(im.size)>0 and len(im.pixels)>0,im.name
        result[im.name]=hashlib.sha256(im.packed_file.data).hexdigest()
    assert not bpy.data.libraries
    assert not list(bpy.utils.blend_paths(absolute=True,packed=False))
    return result

def inspect(folder=OUT):
    edition=MASTER if folder==OUT else folder/MASTER.name
    build=read(folder/'build.json')
    assert __debug__ and sha(OLD)==build['source']==read(PRIOR/'master-check.json')['sha256']
    assert sha(edition)==build['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(OLD),load_ui=False)
    s=bpy.context.scene
    base=capture(s)
    prior=images()
    old=[o for o in s.objects if o.type=='MESH']
    visibility={o.name:(o.hide_render,o.hide_viewport) for o in old}
    baseline=geometry(old)
    old_stats=stats([o for o in old if not o.hide_render])
    previous=sorted(o.name for o in s.objects if o.type=='CAMERA')
    def camera_record(s):
        return {k:[[list(r) for r in s.objects[k].matrix_world],s.objects[k].data.lens] for k in previous}
    poses=camera_record(s)
    bpy.ops.wm.open_mainfile(filepath=str(edition),load_ui=False)
    s=bpy.context.scene
    assert s.camera.name=='Camera_A' and s.render.engine=='CYCLES'
    assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1920,1080,100)
    assert camera_record(s)==poses
    current=capture(s)
    lights={k:v for k,v in current['lights'].items() if k not in base['lights']}
    current['lights']={k:current['lights'][k] for k in base['lights']}
    assert current==base and all(k.startswith('3C / ') for k in lights)
    packed=images()
    assert all(packed.get(k)==v for k,v in prior.items())
    plates={p.name:sha(p) for p in sorted(SOURCE.glob('*.png'))}
    assert len(plates)==10 and set(packed.values())==set(prior.values())|set(plates.values())
    by_name={o.name:o for o in s.objects}
    inherited=[by_name[k] for k in visibility]
    hidden={o.name for o in inherited if visibility[o.name]!=(o.hide_render,o.hide_viewport)}
    assert hidden==set(build['hidden'])
    # Newly hidden meshes have identity world matrices until the dependency
    # graph evaluates them. Reveal in memory, compare, then restore visibility.
    for name in hidden:
        o=by_name[name]
        assert o.hide_render and o.hide_viewport and not visibility[name][0]
        o.hide_viewport=False
    bpy.context.view_layer.update()
    assert geometry(inherited)==baseline,'Inherited geometry or transforms changed'
    for name in hidden:
        o=by_name[name]
        x,y,z=o.matrix_world.translation
        assert -7<x<-4.42 and -2.74<y<2.06 and z<2.96,name
        o.hide_viewport=True
    bpy.context.view_layer.update()
    visible=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
    new=[o for o in visible if o.name not in visibility]
    groups={c.name:stats([o for o in c.objects if o.type=='MESH'])
            for c in bpy.data.collections['3C | Le comptoir'].children}
    assert len(new)==sum(g['placements'] for g in groups.values())
    seats=[o.name for o in inherited if 'stool' in o.name.lower() and not o.hide_render]
    mesh_inventory={}
    for m,n in Counter(o.data for o in new).items():
        mesh_inventory[m.name]=dict(uses=n,vertices=len(m.vertices),triangles=len(m.loops)-2*len(m.polygons),
                                    materials=[v.name for v in m.materials])
    studies={o.name:[[list(v) for v in o.matrix_world],o.data.lens]
             for o in s.objects if o.type=='CAMERA' and o.name not in previous}
    assert len(studies)==4
    contacts={}
    for o in new:
        if any(label in o.name for label in ['Boiler','mill','Latte pitcher','Knock box','Tamping mat','Scale •','Pâtisserie •','Carte •','Sleeved paper','Serving tongs','Origin •','Tea •','Airtight','Pour over','Gooseneck','Olive sprigs','Croissant au beurre','Dessert plate','Lined pastry tray']):
            low=min((o.matrix_world@v.co).z for v in o.data.vertices)
            err=min(abs(low-h) for h in [1.055,1.145,1.7925,2.3125,1.203,1.214,1.3835])
            contacts[o.name]=round(err,8)
    assert max(contacts.values())<.0004,sorted(contacts.items(),key=lambda r:-r[1])[:5]
    return dict(version=build['phase'],blender=bpy.app.version_string,sourceSHA256=sha(OLD),
                sha256=sha(edition),bytes=edition.stat().st_size,master=edition.name,
                cameraErrors=check(s),unchangedCameras=previous,studies=studies,approvedRig=fingerprint(base),
                unchangedLights=len(base['lights']),taskLights=len(lights),taskDigest=fingerprint(lights),
                engine=s.render.engine,look=s.view_settings.look,active=s.camera.name,
                retainedMeshes=len(inherited),originalGeometry=baseline,retired=len(hidden),stools=seats,
                before=old_stats,after=stats(visible),bar=stats(new),groups=groups,inventory=mesh_inventory,
                geometry=geometry(new),libraries=0,unpacked=0,decoded=len(packed),images=packed,
                supportErrorsMetres=contacts)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    folder=Path(args[1]).resolve() if args and args[0]=='rebuild' else OUT
    report=inspect(folder)
    if args==['record']:write(OUT/'master-check.json',report)
    else:
        expected=read(OUT/'master-check.json')
        delta=sorted(k for k in expected.keys()|report.keys() if expected.get(k)!=report.get(k))
        if folder==OUT:assert not delta,delta
        else:
            assert not set(delta)-{'sha256','bytes'},delta
            write(folder/'rebuild-check.json',dict(geometry=report['geometry'],matching=len(report)-len(delta),
                  differing=delta,rebuiltSHA256=report['sha256'],originalSHA256=expected['sha256']))
    print('Validated',report['master'],report['bar'],report['geometry'])
