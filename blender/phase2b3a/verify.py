import bpy,json,hashlib
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parents[2]
out=root/'artifacts/phase2b3a'
b=root/'blender/authored/phase2b3a'
master=b/'Winter-Cafe-2B3A.blend'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(master))
s=bpy.context.scene
images=[i for i in bpy.data.images if i.source=='FILE' and i.filepath]
missing=[i.name for i in images if not i.packed_file]
assert not missing,missing
records=read(root/'artifacts/phase2b2/original-cameras.json')['views']
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
errors={}
for r in records:
    cam=s.objects['Camera_'+r['id']]
    expected=C@Matrix([r['worldMatrix'][i:i+4] for i in range(0,16,4)]).transposed()
    err=max(abs(cam.matrix_world[i][j]-expected[i][j]) for i in range(4) for j in range(4))
    assert err<1e-6 and abs(cam.data.lens-12*r['projectionMatrix'][5])<1e-5
    assert cam.data.sensor_fit=='VERTICAL' and cam.data.sensor_height==24
    assert abs(cam.data.clip_start-.055)<1e-6 and cam.data.clip_end==90
    errors[r['id']]=err
assert s.camera.name=='Camera_A' and (s.render.resolution_x,s.render.resolution_y)==(1920,1080)
for m in ['dark_wood_diff_2k.jpg','plastered_wall_02_diff_2k.jpg','print0.jpg','print1.jpg']:
    assert bpy.data.images[m].packed_file
data=dict(master=master.name,sha256=digest(master),packedImages=len(images),missing=missing,cameraWorldMatrixMaxErrors=errors,active=s.camera.name,renderEngine=s.render.engine,look=s.view_settings.look)
(out/'master-check.json').write_text(json.dumps(data,indent=2))
print(data)
