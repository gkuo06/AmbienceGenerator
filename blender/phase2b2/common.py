from pathlib import Path
import json
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
AUTHORED = ROOT / 'blender/authored/phase2b2'
EVIDENCE = ROOT / 'artifacts/phase2b2'
BASELINE = ROOT / 'blender/baselines/phase2b1'
MASTER = AUTHORED / 'fireplace-authored.blend'
C = Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
for folder in (AUTHORED, EVIDENCE):
    folder.mkdir(parents=True, exist_ok=True)

def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')

def xyz(point):
    x,y,z = point
    return Vector((x,-z,y))

def source_camera(view='D', width=1440, height=900):
    if view == 'A':
        return next(v for v in json.loads((EVIDENCE/'original-cameras.json').read_text())['views'] if v['id']=='A')
    return next(v for v in json.loads((BASELINE/f'cameras-{width}x{height}.json').read_text())['views'] if v['id']==view)

def set_camera(scene, view='D', width=1440, height=900):
    record = source_camera(view, width, height)
    name = 'Camera_'+view
    camera = bpy.data.objects.get(name)
    if camera is None:
        camera = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        bpy.data.collections['Cameras'].objects.link(camera)
    values = record['worldMatrix']
    camera.matrix_world = C @ Matrix(tuple(tuple(values[col*4+row] for col in range(4)) for row in range(4)))
    camera.data.type='PERSP'
    camera.data.sensor_fit='VERTICAL'
    camera.data.sensor_height=24
    camera.data.lens=12*record['projectionMatrix'][5]
    camera.data.shift_x=camera.data.shift_y=0
    camera.data.clip_start=record['near']
    camera.data.clip_end=record['far']
    camera.data.dof.use_dof=False
    scene.camera=camera
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1
    bpy.context.view_layer.update()
    return camera

def cycles(scene, samples=64, device=None):
    choice = EVIDENCE/'devices/selected.json'
    device = device or (json.loads(choice.read_text())['device'] if choice.exists() else 'ONEAPI')
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if device!='CPU': prefs.compute_device_type=device
    prefs.refresh_devices()
    for d in prefs.devices: d.use = d.type==device
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU' if device=='CPU' else 'GPU'
    scene.cycles.samples=samples
    scene.cycles.seed=222
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.015
    scene.cycles.max_bounces=10
    scene.cycles.diffuse_bounces=4
    scene.cycles.glossy_bounces=4
    scene.cycles.transmission_bounces=6
    scene.cycles.transparent_max_bounces=8
    scene.cycles.sample_clamp_indirect=4
    scene.render.threads_mode='FIXED'
    scene.render.threads=12
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    return device

def collection(name):
    col=bpy.data.collections.get(name)
    if col is None:
        col=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col

def place(obj, col):
    for old in list(obj.users_collection): old.objects.unlink(obj)
    col.objects.link(obj)
    return obj
