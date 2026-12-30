"""Check stored cameras, actual landmark meshes and runtime GLB anchors against 2B.1."""
import sys
import json
import math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view
from common import ROOT,MASTER,EVIDENCE,BASELINE,C,set_camera,source_camera,save_json

bpy.ops.wm.open_mainfile(filepath=str(MASTER))
scene=bpy.context.scene
reference=json.loads((ROOT/'blender/landmarks.json').read_text())['points']
names=['Fireplace_00011','Landmark_LeftBrassFinial','Landmark_RightBrassFinial','Furniture_04925']
positions=[bpy.data.objects[name].matrix_world.translation.copy() for name in names]
stored=[]
for view in ('D','A'):
    camera=bpy.data.objects['Camera_'+view];record=source_camera(view)
    values=record['worldMatrix']
    expected=C@Matrix(tuple(tuple(values[col*4+row] for col in range(4)) for row in range(4)))
    delta=max(abs(camera.matrix_world[r][c]-expected[r][c]) for r in range(4) for c in range(4))
    assert delta<1e-6,(view,delta)
    assert camera.data.sensor_fit=='VERTICAL' and abs(camera.data.sensor_height-24)<1e-6
    assert abs(camera.data.lens-12*record['projectionMatrix'][5])<1e-5
    stored.append({'view':view,'worldMatrixMaxError':delta,'lensMm':camera.data.lens,'sensorHeightMm':camera.data.sensor_height,
                   'near':camera.data.clip_start,'far':camera.data.clip_end})
profiles=[]
for width,height in ((1440,900),(1920,1080),(2560,1080)):
    camera=set_camera(scene,'D',width,height)
    original=json.loads((ROOT/f'artifacts/phase2b1/three-landmarks-{width}x{height}.json').read_text())
    points=[]
    for i,(position,definition) in enumerate(zip(positions,reference)):
        ndc=world_to_camera_view(scene,camera,position)
        pixel=[ndc.x*width,(1-ndc.y)*height]
        three=next(p for p in original if p['name']==definition['name'])['pixel']
        error=math.dist(pixel,three)
        assert error<.01,(definition['name'],error)
        source=C.inverted()@position
        world_error=(source-Vector(definition['world'])).length
        assert world_error<1e-6,(definition['name'],world_error)
        point={'name':definition['name'],'object':names[i],'threePixel':three,'blenderPixel':pixel,'errorPixels':error,
               'world':list(source),'worldErrorMetres':world_error,'inFrame':0<=ndc.x<=1 and 0<=ndc.y<=1}
        if width==1440:
            point['measuredReferenceErrorPixels']=math.dist(pixel,definition['referencePixel'])
            assert point['measuredReferenceErrorPixels']<=2
        points.append(point)
    profiles.append({'width':width,'height':height,'landmarks':points,'maxErrorPixels':max(p['errorPixels'] for p in points)})
# Independently reimport the emitted runtime file. glTF conversion happens once in each direction.
runtime=bpy.data.scenes.new('Runtime round-trip verification');bpy.context.window.scene=runtime
bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/assets/fireplace/fireplace-v1.glb'))
anchors=[]
for i,name in ((1,'Landmark_LeftBrassFinial'),(2,'Landmark_RightBrassFinial')):
    matches=[obj for obj in runtime.objects if obj.name.split('.')[0]==name]
    assert len(matches)==1,(name,len(matches))
    delta=(matches[0].matrix_world.translation-positions[i]).length
    assert delta<1e-6,(name,delta)
    anchors.append({'name':name,'roundTripErrorMetres':delta})
report={'pass':True,'storedCameras':stored,'profiles':profiles,'runtimeAnchors':anchors,
        'maximumProjectionErrorPixels':max(p['maxErrorPixels'] for p in profiles),
        'method':'Actual preserved sign/coffee and authored finial mesh origins; Blender camera projection compared with archived Three.js matrices. Runtime GLB anchors checked independently.',
        'limitations':'Geometric projection verification, not automated perceptual feature detection; materials and lighting intentionally differ.'}
save_json(EVIDENCE/'alignment.json',report)
print('ALIGNMENT_PASS',report['maximumProjectionErrorPixels'])
