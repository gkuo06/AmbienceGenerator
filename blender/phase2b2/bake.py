"""Bake editable UV-periodic material patterns into glTF PBR texture tiles."""
import sys
import time
import json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from common import AUTHORED, EVIDENCE, cycles, save_json
from materials import materials, SPECS

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
device=cycles(scene,4)
scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=False
scene.render.bake.margin=8
scene.render.bake.use_clear=True
scene.render.bake.use_selected_to_active=False
scene.render.bake.normal_space='TANGENT'
directory=AUTHORED/'textures';directory.mkdir(parents=True,exist_ok=True)
bpy.ops.mesh.primitive_plane_add(size=1)
plane=bpy.context.object;plane.name='Physical material calibration tile'
colors=plane.data.color_attributes.new(name='SurfaceTint',type='FLOAT_COLOR',domain='CORNER')
for c in colors.data:c.color=(1,1,1,1)
plane.data.color_attributes.active_color=colors
report={'device':device,'source':'Editable Blender graphs including CC0 Poly Haven bark/timber maps','bakes':[]}
all_materials=materials()

def target(mat,name,size,space):
    image=bpy.data.images.new(name,width=size,height=size,alpha=False)
    image.colorspace_settings.name=space
    image.file_format='PNG'
    node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.name='BAKE_TARGET';node.image=image
    for n in mat.node_tree.nodes:n.select=False
    node.select=True;mat.node_tree.nodes.active=node
    return image,node

for name,mat in all_materials.items():
    spec=SPECS[name];size=spec['size'];start=time.perf_counter()
    plane.scale=(spec['tile'],spec['tile'],1)
    plane.data.materials.clear();plane.data.materials.append(mat)
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    output=nodes['Output'];bs=nodes['Surface']
    emission=nodes.new('ShaderNodeEmission')
    emission.inputs['Strength'].default_value=1
    files={}
    for role in ('basecolor','normal','orm'):
        space='sRGB' if role=='basecolor' else 'Non-Color'
        image,node=target(mat,name+'_'+role,size,space)
        if role=='normal':
            links.new(bs.outputs['BSDF'],output.inputs['Surface'])
            bpy.ops.object.bake(type='NORMAL')
        else:
            socket=(nodes[mat['base_pattern_node']].outputs[mat['base_pattern_socket']] if role=='basecolor'
                    else nodes[mat['rough_pattern_node']].outputs[0])
            links.new(socket,emission.inputs['Color']);links.new(emission.outputs[0],output.inputs['Surface'])
            bpy.ops.object.bake(type='EMIT')
        if role=='orm':
            pixels=np.empty(size*size*4,dtype=np.float32);image.pixels.foreach_get(pixels)
            pixels=pixels.reshape((-1,4));rough=pixels[:,0].copy()
            pixels[:,0]=1;pixels[:,1]=np.clip(rough,0,1);pixels[:,2]=spec['metal'];pixels[:,3]=1
            image.pixels.foreach_set(pixels.ravel());image.update()
        path=directory/f'{name.lower()}-{role}.png'
        image.filepath_raw=str(path);image.save()
        files[role]={'path':str(path.relative_to(AUTHORED)).replace('\\','/'),'bytes':path.stat().st_size,
                     'width':size,'height':size,'colorSpace':space}
        nodes.remove(node)
        bpy.data.images.remove(image)
        print('BAKED',name,role,size,flush=True)
    nodes.remove(emission);links.new(bs.outputs['BSDF'],output.inputs['Surface'])
    report['bakes'].append({'material':name,'tileMetres':spec['tile'],'seconds':time.perf_counter()-start,'maps':files})
    save_json(EVIDENCE/'material-bakes.json',report)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(AUTHORED/'material-sources.blend'))
print('MATERIAL_BAKES_COMPLETE',len(report['bakes']))
