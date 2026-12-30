"""A frozen volumetric flame study: no simulation, animation or runtime export."""
import bpy
import random
from common import collection, xyz, place
from materials import Graph

def add_study_fire():
    col=collection('Study_StaticFlames')
    rng=random.Random(2282)
    for index in range(8):
        g=Graph(f'Static fire volume {index}')
        coordinates=g.node('ShaderNodeTexCoord','Local flame coordinates')
        axes=g.node('ShaderNodeSeparateXYZ','Flame axes');g.links.new(coordinates.outputs['Generated'],axes.inputs[0])
        x,y,z=axes.outputs['X'],axes.outputs['Y'],axes.outputs['Z']
        phase=rng.uniform(0,6)
        dx=g.math('SUBTRACT',x,g.math('ADD',.5,g.math('MULTIPLY',g.math('SINE',g.math('ADD',g.math('MULTIPLY',z,9),phase)),.12)))
        dy=g.math('SUBTRACT',y,g.math('ADD',.5,g.math('MULTIPLY',g.math('SINE',g.math('ADD',g.math('MULTIPLY',z,7),phase+2)),.1)))
        radial=g.math('SQRT',g.math('ADD',g.math('MULTIPLY',dx,dx),g.math('MULTIPLY',dy,dy)))
        noise=g.node('ShaderNodeTexNoise','Frozen small-scale turbulence');noise.inputs['Scale'].default_value=5;noise.inputs['Detail'].default_value=3
        g.links.new(coordinates.outputs['Generated'],noise.inputs['Vector'])
        taper=g.math('MULTIPLY',g.math('POWER',g.math('SUBTRACT',1,z),.8),.40)
        field=g.math('ADD',g.math('SUBTRACT',taper,radial),g.math('MULTIPLY',g.math('SUBTRACT',noise.outputs['Fac'],.5),.22))
        field=g.math('MINIMUM',1,g.math('MAXIMUM',0,g.math('MULTIPLY',field,11)))
        field=g.math('MULTIPLY',field,g.math('MINIMUM',1,g.math('MULTIPLY',z,14)))
        blackbody=g.node('ShaderNodeBlackbody','Physical flame temperature')
        temperature=g.math('SUBTRACT',g.math('ADD',1650,g.math('MULTIPLY',field,500)),g.math('MULTIPLY',z,250))
        g.links.new(temperature,blackbody.inputs['Temperature'])
        volume=g.node('ShaderNodeVolumePrincipled','Stationary luminous gas')
        volume.inputs['Color'].default_value=(.24,.11,.025,1)
        g.links.new(g.math('MULTIPLY',field,.025),volume.inputs['Density'])
        g.links.new(blackbody.outputs[0],volume.inputs['Emission Color'])
        g.links.new(g.math('MULTIPLY',g.math('POWER',field,2),21),volume.inputs['Emission Strength'])
        for link in list(g.output.inputs['Surface'].links):g.links.remove(link)
        g.links.new(volume.outputs[0],g.output.inputs['Volume'])
        height=rng.uniform(.18,.43);width=rng.uniform(.08,.15)
        x=-.52+index*.145+rng.uniform(-.05,.05);bottom=.45+rng.uniform(-.025,.035)
        bpy.ops.mesh.primitive_cube_add(size=1,location=xyz((x,bottom+height/2,-5.55+rng.uniform(-.07,.07))))
        obj=bpy.context.object;obj.name=f'Static volume flame {index}';obj.scale=(width,width,height)
        obj.data.materials.append(g.mat);place(obj,col)
        obj['runtime_policy']='Cycles study only; browser retains existing animated shader fire.'
