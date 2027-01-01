"""Derive an inset-lamp edition and render both references without writing to 3C."""
import hashlib
import json
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'blender/authored/phase2b3c/Winter-Cafe-2B3C.blend'
DIGEST = '191e04bcbd71febfe1d084bd5e4073c6ab5893034cfa75914cecd3b678f9d085'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT/'blender/phase2b3b'))


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def open_source():
    assert sha(SOURCE) == DIGEST, 'Unexpected edition'
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE), load_ui=False)
    return bpy.context.scene


def reconcile(s):
    sys.path.insert(0,str(ROOT/'blender/phase2b3d'))
    import derive as d
    _,books,case = d.select(s)
    _,parts = d.fittings(s)
    ledge = [o for o in parts if o.name.split('.')[0] in ('Lamp ledge','Fine edge')]
    assert len(ledge)==2
    placement = d.inset_lamp(books,case,[o for o in parts if o not in ledge])
    for o in ledge:
        bpy.data.objects.remove(o, do_unlink=True)
    lamp, = [o for o in s.objects if o.type=='LIGHT' and abs(o.location.x-2.39)<.1
             and abs(o.location.y-5.285)<.16 and o.location.z<1.6]
    lamp.location = placement['light']
    lamp.data = lamp.data.copy()
    lamp.data.energy *= placement['scale'] ** 2
    lamp.data.shadow_soft_size *= placement['scale']
    bpy.context.view_layer.update()
    return placement


def main():
    import studio
    args=sys.argv[sys.argv.index('--')+1:]
    folder=Path(args[args.index('--out')+1]).resolve()
    folder.mkdir(exist_ok=True, parents=True)
    record=folder.parent/'baseline/B-capture.json'
    frames=json.loads(record.read_text())['views']
    master=ROOT/'blender/authored/phase2b3e/Winter-Cafe-2B3E-r2.blend'
    s = open_source()
    def textures():
        return {i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file}
    original=textures()
    assert len(original)==56,len(original)
    base=folder.name=='approved'
    if not base and not (folder/'edition.json').exists():
        placement=reconcile(s)
        for image in bpy.data.images:
            if image.packed_file: image.use_fake_user=True
        master.parent.mkdir(exist_ok=True,parents=True)
        transforms={o.name:o.matrix_world.copy() for o in s.objects if o.type in ('MESH','LIGHT','CAMERA')}
        if not master.exists():
            bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,copy=True)
        bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False)
        s=bpy.context.scene
        assert set(transforms)=={o.name for o in s.objects if o.type in ('MESH','LIGHT','CAMERA')}
        error=max(abs(a-b) for n,m in transforms.items() for v,w in zip(m,s.objects[n].matrix_world) for a,b in zip(v,w))
        assert error<.00001,error
        (folder/'edition.json').write_text(json.dumps(dict(source=DIGEST,sha256=sha(master),lamp=placement,transformError=error),indent=2,default=float)+'\n')
    if not base:
        assert sha(master)==json.loads((folder/'edition.json').read_text())['sha256']
        if Path(bpy.data.filepath)!=master:
            bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False)
            s=bpy.context.scene
    packed=sum(bool(i.packed_file) for i in bpy.data.images)
    assert textures()==original,(set(original)-set(textures()),packed)
    assert not list(bpy.utils.blend_paths(absolute=True,packed=False))
    for i in bpy.data.images:
        if i.packed_file: assert min(i.size)>0 and len(i.pixels)>0
    print('All original packed files verified',packed,flush=True)
    device = studio.devices(s)
    s.render.engine = 'CYCLES'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1440, 900, 100
    s.render.pixel_aspect_x = s.render.pixel_aspect_y = 1
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_depth = '16'
    s.render.image_settings.color_mode = 'RGB'
    s.cycles.samples = 24
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = .026
    s.cycles.use_denoising = True
    result = dict(masterSHA256=DIGEST if base else sha(master),packed=packed, version=bpy.app.version_string, device=device,
                  samples=s.cycles.samples, resolution=[1440,900], cameras={})
    C = Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
    log=folder/'renders.json'
    if log.exists():
        previous=json.loads(log.read_text())
        assert previous['masterSHA256']==result['masterSHA256']
        result=previous
    extra=['Aisle','Other','Table','Stone','Low','Mid']
    for key in (extra if base else ['D','Detail','Table','A','F','Walk','Cloth']+[k for k in extra if k!='Table']):
        if key in result['cameras']:
            assert sha(folder/('Cycles-'+key+'.png'))==result['cameras'][key]['sha256']
            continue
        v = frames[key]['camera']
        expected = C @ Matrix([v['worldMatrix'][i:i+4] for i in range(0,16,4)]).transposed()
        lens = 12*v['projectionMatrix'][5]
        if key not in ['A','D','F']:
            data = bpy.data.cameras.new('Walking inspection')
            data.sensor_fit = 'VERTICAL'
            data.sensor_height, data.lens = 24,lens
            data.clip_start,data.clip_end = v['near'],v['far']
            cam = bpy.data.objects.new('Inspect '+key,data)
            s.collection.objects.link(cam)
            cam.matrix_world = expected
        else:
            cam = s.objects['Camera_'+key]
        s.camera = cam
        bpy.context.view_layer.update()
        error = max(abs(q-r) for row,other in zip(cam.matrix_world,expected) for q,r in zip(row,other))
        assert error < 1e-6 and abs(cam.data.lens-lens) < 1e-5, (key,error,lens,cam.data.lens)
        assert cam.data.sensor_fit=='VERTICAL' and cam.data.sensor_height==24
        assert abs(cam.data.clip_start-v['near'])<1e-6 and abs(cam.data.clip_end-v['far'])<1e-6
        path = folder/('Cycles-'+key+'.png')
        assert not path.exists(),path
        s.render.filepath = str(path)
        start = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        result['cameras'][key] = dict(error=error,lens=cam.data.lens,seconds=time.perf_counter()-start,
                                      sha256=sha(path),matrix=[list(r) for r in cam.matrix_world])
        log.write_text(json.dumps(result,indent=2)+'\n')
        print('Rendered',key,result['cameras'][key],flush=True)
    assert sha(SOURCE)==DIGEST
    (folder/'renders.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
