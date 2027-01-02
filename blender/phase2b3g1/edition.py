"""Extract the pastry scan and a separate working edition, or match cameras in pristine 3C."""
import hashlib, sys, json
from pathlib import Path
import bpy
from mathutils import Matrix
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'blender/phase2b3b'))
from studio import devices

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def create(out, edition):
    # Use only the outward facing doors and returns. Do not modify shared dresser data.
    if edition.exists(): raise FileExistsError(edition)
    out.mkdir(parents=True,exist_ok=True)
    edition.parent.mkdir(parents=True,exist_ok=True)
    glb=out/'beurre.glb'
    if glb.exists(): raise FileExistsError(glb)
    inventory={}
    doors=[]
    for col in bpy.data.collections:
        if not col.name.startswith(('3C | 01','3C | 06','3C | 07')): continue
        for o in col.objects:
            if o.type!='MESH':continue
            if '01 ' in col.name and not ('Comptoir' in o.name or
                ('Fielded door' in o.name and o.location.x > -5.4)):continue
            if 'Fielded door' in o.name: doors.append(o)
            o.data.calc_loop_triangles()
            inventory[o.name]=len(o.data.loop_triangles)
    assert len(doors)==18
    walnut=doors[0].data.copy()
    walnut.name='G1 | bookmatched walnut study'
    walnut.materials[0]=bpy.data.materials['Oiled walnut']
    for obj in doors: obj.data=walnut
    src=bpy.data.objects['3C / Croissant au beurre']
    obj=bpy.data.objects.new('Beurre',src.data.copy())
    col=bpy.data.collections.new('G1 | Retopology')
    bpy.context.scene.collection.children.link(col)
    col.objects.link(obj)
    obj.data.materials.clear()
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    mod=obj.modifiers.new('Silhouette','DECIMATE')
    mod.ratio=.50
    mod.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    z=min(v.co.z for v in obj.data.vertices)
    for v in obj.data.vertices: v.co.z-=z
    obj.data.calc_loop_triangles()
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,
        export_materials='NONE',export_yup=True,export_animations=False,export_cameras=False)
    # Show the linked, lower-density scan at each of the original case placements.
    obj.data.materials.append(src.data.materials[0])
    for part in list(bpy.data.objects):
        if part.name.startswith('3C / Croissant au beurre'): part.data=obj.data
    col.hide_render=col.hide_viewport=True
    # A normal Blender save discards unreachable packed images, including
    # Image_16 in this scene. Preserve the full reference library, even orphans.
    packed=[im for im in bpy.data.images if im.packed_file]
    assert len(packed)==56
    print('Packed inputs without users:',[im.name for im in packed if not im.users])
    for im in packed: im.use_fake_user=True
    bpy.ops.wm.save_as_mainfile(filepath=str(edition),compress=True,copy=True)
    info=dict(sha256=digest(edition),source=original,doors=len(doors),placed=sum(inventory.values()),
              selection=inventory,beurre=digest(glb),triangles=len(obj.data.loop_triangles))
    with (edition.parent/'selection.json').open('x',encoding='utf8') as f: json.dump(info,f,indent=2)
    print(info['placed'],info['sha256'],info['triangles'],glb.stat().st_size,flush=True)

def render(source,folder):
    # W = C * M. Only convert the world basis. Both cameras already look down local -Z.
    folder.mkdir(parents=True,exist_ok=True)
    s=bpy.context.scene
    print(devices(s),flush=True)
    s.render.engine='CYCLES'
    s.render.use_persistent_data=True
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_min_samples=5
    s.cycles.adaptive_threshold=.044
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_depth='8'
    data=bpy.data.cameras.new('Match')
    s.camera=bpy.data.objects.new('G1 / Match',data)
    s.collection.objects.link(s.camera)
    rot=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
    for name,row in json.loads(source.read_text())['views'].items():
        file=folder/(name+'.png')
        if file.exists(): raise FileExistsError(file)
        c=row['camera']
        m=c['worldMatrix']
        s.camera.matrix_world=rot@Matrix([m[i:i+4] for i in range(0,16,4)]).transposed()
        data.sensor_fit='VERTICAL'
        data.sensor_height=24
        data.lens=c['projectionMatrix'][5]*12
        data.clip_start=c['near']
        data.clip_end=c['far']
        s.render.resolution_x=c['resolution']['width']
        s.render.resolution_y=c['resolution']['height']
        s.render.resolution_percentage=100
        s.cycles.samples=24 if name in ['Pastry','Counter','Contact','Glass'] else 16
        s.render.filepath=str(file)
        bpy.ops.render.render(write_still=True)
        print(name,digest(file),flush=True)

master=ROOT/'blender/authored/phase2b3c/Winter-Cafe-2B3C.blend'
original=digest(master)
assert original=='191e04bcbd71febfe1d084bd5e4073c6ab5893034cfa75914cecd3b678f9d085'
bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False)
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='build': create(Path(args[1]),Path(args[2]).resolve())
elif args[0]=='reference':
    for i in range(1,len(args),2): render(Path(args[i]),Path(args[i+1]))
else: raise ValueError(args)
assert digest(master)==original
