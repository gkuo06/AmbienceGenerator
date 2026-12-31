"""Matched 3C references. Never save the opened master or change its cameras."""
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


def select(s):
    visible = [o for o in s.objects if o.type == 'MESH' and not o.hide_render]
    chair, = [o for o in visible if 'Fauteuil / oat' in o.name]
    books = [o for o in visible if any(c.name.endswith('Salon / bay 03') for c in o.users_collection)]
    case = [o for o in visible if any(c.name == 'Bookshelves' for c in o.users_collection)
            and abs(o.location.x-2.57)<.82 and o.location.z < 3.1 and abs(o.location.y-5.72)<.24]
    return chair, books, case


def main():
    import studio
    folder, record = sys.argv[sys.argv.index('--')+1:]
    folder = Path(folder).resolve()
    folder.mkdir(exist_ok=False, parents=True)
    frames = json.loads(Path(record).read_text())['views']
    s = open_source()
    chair, books, case = select(s)
    print('Survey', chair.name, len(books), len(case), [(o.name, o.data.name) for o in books if 'Binding' not in o.data.name], flush=True)
    for o in case:
        print(o.name, o.active_material.name, [round(n,4) for n in (*o.location,*o.dimensions)], flush=True)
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
    result = dict(masterSHA256=DIGEST, version=bpy.app.version_string, device=device,
                  samples=s.cycles.samples, resolution=[1440,900], cameras={})
    C = Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
    for key in ['Cloth','Shelf','Foot','Detail','Bay','Fen','F']:
        v = frames[key]['camera']
        expected = C @ Matrix([v['worldMatrix'][i:i+4] for i in range(0,16,4)]).transposed()
        lens = 12*v['projectionMatrix'][5]
        if key != 'F':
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
        s.render.filepath = str(path)
        start = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        result['cameras'][key] = dict(error=error,lens=cam.data.lens,seconds=time.perf_counter()-start,
                                      sha256=sha(path),matrix=[list(r) for r in cam.matrix_world])
        print('Rendered',key,result['cameras'][key],flush=True)
    assert sha(SOURCE)==DIGEST
    (folder/'renders.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
