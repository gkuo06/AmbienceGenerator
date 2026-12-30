"""Build the separate, fully editable Phase 2B.2 authored master."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import json
from mathutils import Vector
from common import ROOT, AUTHORED, EVIDENCE, BASELINE, MASTER, collection, place, xyz, cycles, set_camera, save_json
from materials import materials
from geometry import Hearth
from study_fire import add_study_fire

bpy.ops.wm.open_mainfile(filepath=str(BASELINE/'winter-cafe-master.blend'))
scene=bpy.context.scene
original=collection('Reference_OriginalFireplace')
original.hide_render=True
original.hide_viewport=True
retained=[]
for obj in list(bpy.data.collections['Fireplace'].objects):
    if obj.name=='Fireplace_00011':
        retained.append(obj.name)
    else:place(obj,original)
construction=bpy.data.scenes.new('Isolated fireplace construction')
bpy.context.window.scene=construction
col=collection('Authored_Fireplace')
builder=Hearth(col,materials())
objects=builder.build()
bpy.context.window.scene=scene
construction.collection.children.unlink(col)
scene.collection.children.link(col)
bpy.data.scenes.remove(construction)
print('Geometry construction complete:',len(objects),'objects',flush=True)
add_study_fire()

rig=collection('Lighting_FireplaceStudy')
for obj in scene.objects:
    if obj.type!='LIGHT':continue
    obj.data.use_shadow=True
    if (obj.location-xyz((0,.9,-4.9))).length<.01:
        obj.data.energy=0
        obj['phase2b2_note']='Replaced by shadowed fire sources inside the firebox'
    if (obj.location-xyz((0,2.6,-3.2))).length<.01:
        obj.data.energy=65
        obj.data.shadow_soft_size=.8

def area(name,position,target,power,color,size,size_y=None):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.color=color
    data.shape='RECTANGLE';data.size=size;data.size_y=size_y or size
    obj=bpy.data.objects.new(name,data);rig.objects.link(obj);obj.location=xyz(position)
    obj.rotation_euler=(xyz(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj

area('Fire | broad ember illumination',(0,.29,-5.49),(0,1.4,-5.67),12,(1,.24,.035),1.25,.32)
data=bpy.data.lights.new('Fire | warm interior glow','POINT');data.energy=16;data.color=(1,.31,.055);data.shadow_soft_size=.22
obj=bpy.data.objects.new(data.name,data);rig.objects.link(obj);obj.location=xyz((-.12,.67,-5.60))
area('Hearth | soft reflected fill',(-1.9,1.8,-3.6),(0,.95,-5.62),34,(1,.84,.67),1.6,1.2)
area('Hearth | quiet cool edge',(1.7,2.3,-4.15),(0,1.1,-5.5),18,(.52,.66,1),1.2,1.6)
world=bpy.data.worlds.new('Winter evening | low indirect fill');world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.20,.27,.40,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.12
scene.world=world
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.3
scene.view_settings.gamma=1
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
device=cycles(scene,64)
set_camera(scene,'D')
set_camera(scene,'A')
set_camera(scene,'D')
camera=bpy.data.objects.new('Camera_Detail',bpy.data.cameras.new('Camera_Detail'))
bpy.data.collections['Cameras'].objects.link(camera)
camera.location=xyz((-.85,1.27,-3.5))
camera.rotation_euler=(xyz((0,.87,-5.61))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.sensor_fit='VERTICAL';camera.data.sensor_height=24;camera.data.lens=36
camera.data.clip_start=.055;camera.data.clip_end=90
camera.data.dof.use_dof=False
scene['phase']='2B.2 authored fireplace'
scene['source_baseline']='winter-cafe/105c306-rail1'
scene['authored_revision']='hearth-2b2-v1'
scene['source_policy']='Original geometry; original shaders plus CC0 Poly Haven bark_brown_01 and rough_wood photographs'
scene['preserved_landmarks']='Sign, left/right brass finial centers, coffee surface'
scene['runtime_asset_pivot']='World origin in metres; glTF exporter converts Z-up back to Y-up once'
triangles=sum(sum(len(p.vertices)-2 for p in obj.data.polygons) for obj in objects)
save_json(EVIDENCE/'authored-geometry.json',{
    'revision':'hearth-2b2-v1','objects':len(objects),'triangles':triangles,
    'materials':sorted(builder.m),'retainedOriginalMeshes':retained,
    'hiddenOriginalMeshes':len(original.objects),'device':device,
    'openingMetres':{'width':1.96,'bottom':.21,'top':1.67,'frontZ':-5.30,'backZ':-5.875},
    'hearthMetres':{'width':3.15,'depth':.96,'height':.21,'centerXZ':[0,-5.49]},
    'notes':['Original Camera D matrices and sign are preserved.','This file records source geometry before runtime simplification.']
})
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=1
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER))
print('AUTHORED_MASTER',str(MASTER),'objects',len(objects),'triangles',triangles)
