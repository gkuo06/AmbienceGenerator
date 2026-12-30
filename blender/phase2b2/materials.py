"""Editable physical-scale shaders, with CC0 photographic bark and timber detail."""
import bpy
import math
from common import AUTHORED

SPECS = {
    'Limestone': {'tile':1.0,'size':1024,'rough':.70,'metal':0},
    'Firebrick': {'tile':.5,'size':1024,'rough':.88,'metal':0},
    'Mortar': {'tile':.35,'size':512,'rough':.96,'metal':0},
    'SplitOak': {'tile':.65,'size':1024,'rough':.78,'metal':0},
    'EndGrain': {'tile':.3,'size':512,'rough':.82,'metal':0},
    'Bark': {'tile':.65,'size':1024,'rough':.91,'metal':0},
    'Charcoal': {'tile':.3,'size':512,'rough':.91,'metal':0},
    'Ash': {'tile':.3,'size':512,'rough':.98,'metal':0},
    'Iron': {'tile':.4,'size':512,'rough':.49,'metal':1},
    'Brass': {'tile':.3,'size':512,'rough':.33,'metal':1},
    'Ember': {'tile':.3,'size':512,'rough':.92,'metal':0,'emission':3.5},
}

class Graph:
    def __init__(self,name):
        self.mat=bpy.data.materials.new('Hearth_'+name)
        self.mat.use_nodes=True
        self.nodes=self.mat.node_tree.nodes
        self.links=self.mat.node_tree.links
        self.nodes.clear()
        self.bs=self.node('ShaderNodeBsdfPrincipled','Surface')
        self.output=self.node('ShaderNodeOutputMaterial','Output')
        self.links.new(self.bs.outputs['BSDF'],self.output.inputs['Surface'])
        self.uv=self.node('ShaderNodeTexCoord','Physical UV').outputs['UV']
        sep=self.node('ShaderNodeSeparateXYZ','UV axes')
        self.links.new(self.uv,sep.inputs[0])
        self.u,self.v=sep.outputs['X'],sep.outputs['Y']
    def node(self,kind,name):
        n=self.nodes.new(kind); n.name=n.label=name; return n
    def math(self,op,a,b=None,name=None):
        n=self.node('ShaderNodeMath',name or op); n.operation=op
        for i,value in enumerate((a,b)):
            if value is None: continue
            if isinstance(value,(int,float)): n.inputs[i].default_value=value
            else: self.links.new(value,n.inputs[i])
        return n.outputs[0]
    def noise(self,scale,detail=3,rough=.65):
        # A 4D torus keeps baked UV tiles continuous at both edges.
        comb=self.node('ShaderNodeCombineXYZ',f'Tile coordinates {scale}')
        for i,value in enumerate((self.math('COSINE',self.math('MULTIPLY',self.u,2*math.pi)),
                                  self.math('SINE',self.math('MULTIPLY',self.u,2*math.pi)),
                                  self.math('COSINE',self.math('MULTIPLY',self.v,2*math.pi)))):
            self.links.new(value,comb.inputs[i])
        n=self.node('ShaderNodeTexNoise',f'Mineral scale {scale}')
        n.noise_dimensions='4D'
        self.links.new(comb.outputs[0],n.inputs['Vector'])
        self.links.new(self.math('SINE',self.math('MULTIPLY',self.v,2*math.pi)),n.inputs['W'])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=rough
        return n.outputs['Fac']
    def ramp(self,value,colors,name):
        n=self.node('ShaderNodeValToRGB',name)
        ramp=n.color_ramp
        for e in list(ramp.elements)[2:]: ramp.elements.remove(e)
        for i,(position,color) in enumerate(colors):
            e=ramp.elements[i] if i<2 else ramp.elements.new(position)
            e.position=position; e.color=(*color,1)
        ramp.interpolation='EASE'
        self.links.new(value,n.inputs[0]); return n.outputs['Color']
    def mix(self,a,b,fac,name='Layered color'):
        n=self.node('ShaderNodeMixRGB',name)
        if isinstance(fac,(int,float)):n.inputs[0].default_value=fac
        else:self.links.new(fac,n.inputs[0])
        for i,val in ((1,a),(2,b)):
            if isinstance(val,tuple):n.inputs[i].default_value=(*val,1)
            else:self.links.new(val,n.inputs[i])
        return n.outputs[0]
    def photograph(self,asset,role):
        suffix={'color':'diff_2k.jpg','normal':'nor_gl_2k.png','rough':'rough_2k.jpg','height':'disp_2k.png'}[role]
        image=bpy.data.images.load(str(AUTHORED/'sources'/f'{asset}_{suffix}'),check_existing=True)
        image.colorspace_settings.name='sRGB' if role=='color' else 'Non-Color'
        n=self.node('ShaderNodeTexImage',f'CC0 {asset} {role}');n.image=image;n.extension='REPEAT'
        # Photographs have vertical fibres; the log's U axis follows its length.
        uv=self.node('ShaderNodeCombineXYZ',f'Longitudinal {role} UV')
        self.links.new(self.v,uv.inputs['X']);self.links.new(self.u,uv.inputs['Y'])
        self.links.new(uv.outputs[0],n.inputs['Vector'])
        return n.outputs['Color']
    def finish(self,color,height,roughness,metal=0,bump=.001,emission=None):
        # Vertex tints carry per-piece variation and soot in both Blender and glTF.
        vc=self.node('ShaderNodeVertexColor','Per-piece mineral / soot variation');vc.layer_name='SurfaceTint'
        mul=self.node('ShaderNodeMixRGB','Source color');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
        self.links.new(color,mul.inputs[1]);self.links.new(vc.outputs['Color'],mul.inputs[2])
        self.links.new(mul.outputs[0],self.bs.inputs['Base Color'])
        self.mat['base_pattern_node']=color.node.name
        self.mat['base_pattern_socket']=color.name
        self.mat['rough_pattern_node']=roughness.node.name
        self.links.new(roughness,self.bs.inputs['Roughness'])
        self.bs.inputs['Metallic'].default_value=metal
        self.bs.inputs['Specular IOR Level'].default_value=.35 if not metal else .5
        normal=self.node('ShaderNodeBump','Microscopic surface relief')
        normal.inputs['Distance'].default_value=bump
        normal.inputs['Strength'].default_value=.6
        self.links.new(height,normal.inputs['Height'])
        self.links.new(normal.outputs['Normal'],self.bs.inputs['Normal'])
        if emission:
            self.links.new(color,self.bs.inputs['Emission Color'])
            self.bs.inputs['Emission Strength'].default_value=emission
        return self.mat

def make_material(name):
    g=Graph(name); spec=SPECS[name]
    slow=g.noise(1.4,4); fine=g.noise(85,2)
    rough=g.math('ADD',g.math('MULTIPLY',fine,.14),spec['rough']-.07)
    if name=='Limestone':
        sediment=g.math('SINE',g.math('ADD',g.math('MULTIPLY',g.v,math.pi*18),g.math('MULTIPLY',slow,6)))
        veins=g.math('POWER',g.math('ABSOLUTE',sediment),12)
        pores=g.math('LESS_THAN',g.noise(65,2),.28)
        fossils=g.math('GREATER_THAN',g.noise(14,2),.72)
        color=g.ramp(slow,[(.12,(.40,.35,.28)),(.42,(.57,.52,.43)),(.78,(.68,.63,.54))],'Oolitic limestone strata')
        color=g.mix(color,(.44,.39,.31),g.math('MULTIPLY',veins,.15),'Restrained sediment veins')
        color=g.mix(color,(.76,.72,.64),g.math('MULTIPLY',fossils,.35),'Small calcite inclusions')
        color=g.mix(color,(.23,.20,.16),g.math('MULTIPLY',pores,.28),'Open limestone pores')
        height=g.math('ADD',g.math('MULTIPLY',fine,.35),g.math('MULTIPLY',pores,-.8))
        mat=g.finish(color,height,rough,bump=.0018)
    elif name in ('SplitOak','Bark'):
        asset='rough_wood' if name=='SplitOak' else 'bark_brown_01'
        photo=g.photograph(asset,'color')
        color=g.mix(photo,(.035,.022,.012),.27 if name=='SplitOak' else .38,'Heat-aged photographed grain')
        rough=g.math('MAXIMUM',g.photograph(asset,'rough'),.77 if name=='SplitOak' else .86)
        mat=g.finish(color,g.photograph(asset,'height'),rough,bump=.002 if name=='SplitOak' else .005)
        normal=g.node('ShaderNodeNormalMap','Photographic tangent relief')
        g.links.new(g.photograph(asset,'normal'),normal.inputs['Color'])
        normal.inputs['Strength'].default_value=.8
        g.links.new(normal.outputs['Normal'],g.nodes['Microscopic surface relief'].inputs['Normal'])
    elif name=='EndGrain':
        u=g.math('SUBTRACT',g.u,.5);v=g.math('SUBTRACT',g.v,.5)
        radius=g.math('SQRT',g.math('ADD',g.math('MULTIPLY',u,u),g.math('MULTIPLY',v,v)))
        rings=g.math('SINE',g.math('ADD',g.math('MULTIPLY',radius,265),g.math('MULTIPLY',g.noise(3.5,4),8)))
        rings=g.math('ADD',g.math('MULTIPLY',rings,.5),.5)
        color=g.ramp(rings,[(.1,(.14,.092,.047)),(.3,(.22,.15,.083)),(.9,(.27,.19,.11))],'Irregular annual growth rings')
        color=g.mix(color,(.045,.029,.016),g.math('MULTIPLY',slow,.24),'Heat-stained end grain')
        mat=g.finish(color,g.math('ADD',rings,g.math('MULTIPLY',fine,.25)),rough,bump=.0008)
    elif name in ('Charcoal','Ember'):
        vor=g.node('ShaderNodeTexVoronoi','Charred cellular cracks');vor.feature='DISTANCE_TO_EDGE';vor.distance='EUCLIDEAN'
        g.links.new(g.uv,vor.inputs['Vector']);vor.inputs['Scale'].default_value=24
        edge=vor.outputs['Distance']
        if name=='Charcoal':
            color=g.ramp(edge,[(.012,(.004,.003,.002)),(.035,(.025,.022,.019)),(.14,(.06,.055,.045))],'Alligator char crust')
        else:
            color=g.ramp(edge,[(.006,(.85,.085,.002)),(.020,(.32,.012,.0005)),(.07,(.007,.001,.0001))],'Ember fissures beneath char')
        mat=g.finish(color,g.math('ADD',edge,g.math('MULTIPLY',fine,.12)),rough,bump=.006,emission=spec.get('emission'))
    elif name=='Firebrick':
        color=g.ramp(slow,[(.15,(.22,.13,.075)),(.45,(.43,.29,.17)),(.8,(.57,.42,.27))],'Fired clay mineral clusters')
        specks=g.math('LESS_THAN',g.noise(55,2),.30)
        color=g.mix(color,(.13,.09,.055),g.math('MULTIPLY',specks,.45),'Coarse fireclay grains')
        height=g.math('ADD',fine,g.math('MULTIPLY',specks,-.65))
        mat=g.finish(color,height,rough,bump=.0025)
    elif name in ('Mortar','Ash'):
        colors=([(.18,(.12,.105,.085)),(.5,(.28,.25,.21)),(.8,(.39,.36,.31))] if name=='Mortar' else
                [(.15,(.055,.047,.039)),(.45,(.19,.18,.16)),(.8,(.46,.44,.40))])
        color=g.ramp(g.math('ADD',g.math('MULTIPLY',slow,.65),g.math('MULTIPLY',fine,.35)),colors,'Mineral fines and aggregate')
        mat=g.finish(color,fine,rough,bump=.0012)
    elif name=='Iron':
        color=g.ramp(slow,[(.15,(.017,.015,.014)),(.6,(.055,.048,.039)),(.85,(.10,.065,.037))],'Forged iron and restrained oxidation')
        mat=g.finish(color,g.noise(60,3),rough,metal=1,bump=.0006)
    else:
        color=g.ramp(slow,[(.15,(.29,.18,.06)),(.5,(.64,.43,.16)),(.85,(.82,.61,.29))],'Aged brass polish and patina')
        mat=g.finish(color,g.noise(120,2),rough,metal=1,bump=.00018)
    mat['hearth_material']=name
    mat['tile_metres']=spec['tile']
    mat['bake_size']=spec['size']
    mat['source']=('CC0 Poly Haven / '+('rough_wood' if name=='SplitOak' else 'bark_brown_01')
                   if name in ('SplitOak','Bark') else 'Original procedural material')
    return mat

def materials():
    return {name:make_material(name) for name in SPECS}
