"""Simplify and export ONLY the fireplace; keep the high-detail master untouched."""
import sys
import json
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Matrix
from common import ROOT, AUTHORED, EVIDENCE, MASTER, xyz, cycles, save_json
from materials import SPECS

bpy.ops.wm.open_mainfile(filepath=str(MASTER))
source=bpy.context.scene
runtime=bpy.data.scenes.new('Runtime fireplace only')
bpy.context.window.scene=runtime
runtime.unit_settings.system='METRIC';runtime.unit_settings.scale_length=1
cycles(runtime,16)
runtime.cycles.use_denoising=False
runtime.cycles.use_adaptive_sampling=False
objects=[]
original_triangles=0
for original in list(bpy.data.collections['Authored_Fireplace'].objects):
    if original.type!='MESH':continue
    obj=original.copy();obj.data=original.data.copy();runtime.collection.objects.link(obj)
    obj.data.transform(original.matrix_world)
    obj.matrix_world=Matrix.Identity(4)
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    triangles=sum(len(p.vertices)-2 for p in obj.data.polygons);original_triangles+=triangles
    role=obj.get('hearth_part')
    ratio=.45 if role=='Firewood' else .32 if role=='Firebrick' else .60 if role=='Limestone' else .72
    if triangles>24:
        modifier=obj.modifiers.new('Runtime geometry reduction','DECIMATE');modifier.ratio=ratio
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    if role=='Firebrick':
        # Decimation can leave interpolated corner normals from the pre-collapse bevel.
        # Refractory brick faces stay flat; bevel facets retain their actual geometric normals.
        for polygon in obj.data.polygons:polygon.use_smooth=False
    objects.append(obj)
bpy.ops.object.select_all(action='DESELECT')
for obj in objects:obj.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
bpy.ops.object.join()
mesh=bpy.context.object;mesh.name='Hearth_Optimized'
# Unique UV1 is reserved for a compact local contact-occlusion bake. UV0 keeps physical tiling.
mesh.data.uv_layers.active_index=0
mesh.data.uv_layers[0].name='UVMap'
mesh.data.uv_layers.new(name='ContactUV')
mesh.data.uv_layers.active_index=1
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15192,island_margin=.006,area_weight=.4,correct_aspect=True)
bpy.ops.object.mode_set(mode='OBJECT')

runtime_mats={}
directory=AUTHORED/'textures'
for name,spec in SPECS.items():
    mat=bpy.data.materials.new('Runtime_'+name);mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=1;bs.inputs['Metallic'].default_value=1
    bs.inputs['Specular IOR Level'].default_value=.35 if not spec['metal'] else .5
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='UVMap'
    maps={}
    for role in ('basecolor','normal','orm'):
        path=directory/f'{name.lower()}-{role}.png'
        image=bpy.data.images.load(str(path),check_existing=True)
        image.colorspace_settings.name='sRGB' if role=='basecolor' else 'Non-Color'
        tex=nodes.new('ShaderNodeTexImage');tex.image=image;tex.extension='REPEAT'
        links.new(uv.outputs['UV'],tex.inputs['Vector']);maps[role]=tex
    links.new(maps['basecolor'].outputs['Color'],bs.inputs['Base Color'])
    normal=nodes.new('ShaderNodeNormalMap');normal.uv_map='UVMap'
    links.new(maps['normal'].outputs['Color'],normal.inputs['Color']);links.new(normal.outputs['Normal'],bs.inputs['Normal'])
    separate=nodes.new('ShaderNodeSeparateColor');separate.mode='RGB'
    links.new(maps['orm'].outputs['Color'],separate.inputs['Color'])
    links.new(separate.outputs['Green'],bs.inputs['Roughness']);links.new(separate.outputs['Blue'],bs.inputs['Metallic'])
    if spec.get('emission'):
        links.new(maps['basecolor'].outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=spec['emission']
    mat['material_source']='Baked from original Phase 2B.2 Blender shader'
    runtime_mats[name]=mat
for slot in mesh.material_slots:
    original=slot.material
    slot.material=runtime_mats[original['hearth_material']]

# Bake finite-range contact occlusion, not light or the entire café into the albedo.
size=1024
ao=bpy.data.images.new('Hearth_contact_occlusion',width=size,height=size,alpha=False)
ao.colorspace_settings.name='Non-Color';ao.file_format='PNG'
temporary=[]
for mat in runtime_mats.values():
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    output=nodes.get('Material Output');old=output.inputs['Surface'].links[0].from_socket
    target=nodes.new('ShaderNodeTexImage');target.image=ao;nodes.active=target
    occlusion=nodes.new('ShaderNodeAmbientOcclusion');occlusion.inputs['Distance'].default_value=.18
    occlusion.samples=16
    emission=nodes.new('ShaderNodeEmission')
    links.new(occlusion.outputs['AO'],emission.inputs['Color']);links.new(emission.outputs[0],output.inputs['Surface'])
    temporary.append((mat,old,target,occlusion,emission))
runtime.render.bake.margin=10;runtime.render.bake.use_clear=True
runtime.render.bake.use_selected_to_active=False
bpy.context.view_layer.objects.active=mesh
bpy.ops.object.select_all(action='DESELECT');mesh.select_set(True)
bpy.ops.object.bake(type='EMIT')
ao.filepath_raw=str(directory/'contact-occlusion.png');ao.save()
settings=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
settings.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
for mat,old,target,occlusion,emission in temporary:
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    links.new(old,nodes.get('Material Output').inputs['Surface'])
    for node in (target,occlusion,emission):nodes.remove(node)
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='ContactUV'
    tex=nodes.new('ShaderNodeTexImage');tex.image=ao;tex.extension='EXTEND'
    links.new(uv.outputs['UV'],tex.inputs['Vector'])
    group=nodes.new('ShaderNodeGroup');group.node_tree=settings
    links.new(tex.outputs['Color'],group.inputs['Occlusion'])
mesh.data.uv_layers.active_index=0
root=bpy.data.objects.new('Fireplace_Root',None);runtime.collection.objects.link(root);mesh.parent=root
root['asset']='Winter Café authored limestone fireplace'
root['revision']='hearth-2b2-v1';root['units']='metres'
root['source']='Original geometry; baked shaders include CC0 Poly Haven rough_wood and bark_brown_01'
for name,p in [('Landmark_LeftBrassFinial',(-.82,.43,-5.18)),('Landmark_RightBrassFinial',(.82,.43,-5.18))]:
    anchor=bpy.data.objects.new(name,None);runtime.collection.objects.link(anchor);anchor.location=xyz(p);anchor.parent=root
    anchor['purpose']='Preserved finial center; corresponding source mesh checked independently in the authored master'
# glTF otherwise traverses other scenes, whose old selection flags may still be set.
# Remove the reference scene from this in-memory export session before serializing.
# The source .blend on disk remains untouched.
bpy.data.scenes.remove(source)
bpy.ops.outliner.orphans_purge(do_recursive=True)
for anchor in runtime.objects:
    if anchor.get('purpose'):anchor.name=anchor.name.split('.')[0]
bpy.ops.object.select_all(action='SELECT')
dest=ROOT/'public/assets/fireplace/fireplace-v1.glb';dest.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,use_active_scene=True,export_yup=True,
    export_apply=True,export_animations=False,export_cameras=False,export_lights=False,
    export_extras=True,export_vertex_color='NAME',export_vertex_color_name='SurfaceTint',export_all_vertex_colors=False,
    export_image_format='AUTO',export_materials='EXPORT')
triangles=sum(len(p.vertices)-2 for p in mesh.data.polygons)
report={'sourceTriangles':original_triangles,'runtimeTriangles':triangles,'materials':len(runtime_mats),
    'meshObjects':1,'glbBytes':dest.stat().st_size,'glb':str(dest.relative_to(ROOT)).replace('\\','/'),
    'textureFiles':[{'file':p.name,'bytes':p.stat().st_size} for p in sorted(directory.glob('*.png'))],
    'contactOcclusion':{'resolution':[size,size],'distanceMetres':.18,'uv':'ContactUV'},
    'coordinates':'Blender Z-up to glTF Y-up once, world-origin pivot in metres',
    'excluded':'Café shell, furnishings, original sign, collision proxies, lights and static study flames'}
save_json(EVIDENCE/'runtime-export.json',report)
# This save contains only the runtime scene. It never overwrites the authored master.
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(AUTHORED/'fireplace-runtime.blend'))
print('RUNTIME_FIREPLACE',json.dumps(report))
