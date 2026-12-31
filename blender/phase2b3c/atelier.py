"""Millwork, surface recipes and reusable parts. Blender coordinates, metres, +X faces the room."""
import bpy, math, random
from math import pi, sin, cos, exp, sqrt, atan2
from mathutils import Vector, Matrix
from preflight import ROOT
from workshop import Piece as Base, at, axis, scale, signpow, I, TAU, tree, node

SOURCE=ROOT/'blender/source-assets/phase2b3c'
M={}
groups={}
parts={}
rng=random.Random(310121)
rand=rng.uniform
BAR='01  Stone and joinery'
SHELF='02  Étagère'
CAFE='03  Three group machine'
PREP='04  Grinding and preparation'
CHINA='05  Service and porcelain'
CASE='06  Vitrine'
FOOD='07  Viennoiserie and petits gâteaux'
RIG='08  Local task light'
STUDY='09  Review cameras'
EAST=axis(pi/2,'Y')
# Orient a local XY artwork or dial in the world YZ plane.
FACE=axis(pi/2) @ axis(pi/2,'X')

def init():
    main=bpy.data.collections.new('3C | Le comptoir')
    bpy.context.scene.collection.children.link(main)
    for g in (BAR,SHELF,CAFE,PREP,CHINA,CASE,FOOD,RIG,STUDY):
        groups[g]=bpy.data.collections.new('3C | '+g)
        main.children.link(groups[g])
    materials()

def place(name,data,T,g):
    o=bpy.data.objects.new('3C / '+name,data)
    groups[g].objects.link(o)
    o.matrix_world=T
    return o

class Piece(Base):
    def mesh(self):
        mesh=super().mesh()
        mesh.name='3C / '+self.name
        return mesh
    def finish(self,g,T=I):
        return place(self.name,self.mesh(),T,g)
    def panel(self,m,p,w,h,depth,r=.002,T=I):
        self.slab(m,(0,0,0),w,h,depth,r,T=T@at(*p)@FACE)
    def disc(self,m,p,r,depth,T=I,n=40):
        e=min(r*.13,depth*.29,.0017)
        self.turn(m,[(0,0),(r-e,0),(r,e),(r,depth-e),(r-e,depth),(0,depth)],n=n,T=T@at(*p)@FACE)
    def print(self,key,p,w,h,T=I):
        self.patch(M[key],1,1,lambda u,v:(0,(u-.5)*w,(v-.5)*h),lambda u,v:(u,v),T=T@at(*p),smooth=False)
    def tube(self,m,points,r,n=12,T=I):
        # Corner cutting for a continuous bent tube.
        for _ in range(3):
            points=[points[0]]+[Vector(a).lerp(Vector(b),t) for a,b in zip(points,points[1:]) for t in (.25,.75)]+[points[-1]]
        self.sweep(m,points,r,n,T)
    def screw(self,p,r=.003,T=I):
        self.disc(M['nickel'],p,r,.0014,T,n=18)
        self.panel(M['ink'],(.0014,0,0),1.46*r,.00055,.0002,.00006,T@at(*p)@axis(rand(-2,2),'X'))

def linked(key,fn,T,g,name=None):
    if key not in parts:
        q=Piece(key)
        fn(q)
        parts[key]=q.mesh()
    return place(name or key,parts[key],T,g)

def light(name,p,target,width,height,power,tint):
    lamp=bpy.data.lights.new('3C / '+name,'AREA')
    lamp.shape='RECTANGLE'
    lamp.size=width
    lamp.size_y=height
    lamp.energy=power
    lamp.color=tint
    ray=Vector(target)-Vector(p)
    R=ray.to_track_quat('-Z','Y').to_matrix().to_4x4() if abs(ray.x)+abs(ray.y)>.0001 else I
    return place(name,lamp,at(*p)@R,RIG)

def surface(name,c,r,metal=0,coat=0,texture=None):
    m=M[name]=bpy.data.materials.new('3C / '+name)
    m.use_nodes=True
    m.diffuse_color=(*c,1)
    n,link,b=tree(m)
    b.inputs['Base Color'].default_value=(*c,1)
    b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=r
    b.inputs['Coat Weight'].default_value=coat
    b.inputs['Coat Roughness'].default_value=.19
    if texture:
        frequency,depth,contrast,stretch=texture
        coord=node(n,'TexCoord',-1230,0)
        mapping=node(n,'VectorMath',-1030,0)
        mapping.operation='MULTIPLY'
        mapping.inputs[1].default_value=stretch
        link(coord.outputs['Object'],mapping.inputs[0])
        noise=node(n,'TexNoise',-800,0)
        noise.inputs['Scale'].default_value=frequency
        noise.inputs['Detail'].default_value=4.5
        link(mapping.outputs[0],noise.inputs[0])
        bump=node(n,'Bump',-320,-480)
        bump.inputs['Strength'].default_value=.3
        bump.inputs['Distance'].default_value=depth
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],b.inputs['Normal'])
        mix=node(n,'MixRGB',-280,180)
        mix.inputs[1].default_value=(*(a*(1-contrast) for a in c),1)
        mix.inputs[2].default_value=(*(a*(1+contrast) for a in c),1)
        link(noise.outputs[0],mix.inputs[0])
        link(mix.outputs[0],b.inputs[0])
        rough=node(n,'MapRange',-490,-130)
        rough.inputs[3].default_value=max(.06,r-.115)
        rough.inputs[4].default_value=r+.115
        link(noise.outputs[0],rough.inputs[0])
        link(rough.outputs[0],b.inputs['Roughness'])
    return n,link,b

def materials():
    iso=(1,1,1)
    surface('ink',(.006,.007,.008),.48)
    surface('rubber',(.014,.017,.019),.71,texture=(677,.00029,.35,iso))
    surface('graphite',(.025,.032,.034),.35,.28,.17,(265,.00012,.39,iso))
    surface('lacquer',(.014,.064,.055),.24,.26,.52,(59,.000048,.27,iso))
    surface('gilt',(.72,.389,.126),.243,.94,.09,(134,.000056,.42,(1,1,4)))
    surface('nickel',(.71,.732,.75),.153,.99,.03,(124,.000018,.13,iso))
    n,link,b=surface('inox',(.49,.537,.565),.29,.94,.05,(308,.00005,.23,(1,.11,8)))
    for socket in b.inputs:
        if socket.name in ('Anisotropic IOR Level','Anisotropic'):socket.default_value=.48
    surface('copper',(.59,.202,.084),.29,.91,.1,(250,.00008,.32,iso))
    surface('ivory',(.831,.786,.677),.208,0,.32,(119,.000075,.065,iso))
    surface('sage',(.145,.285,.234),.222,0,.31,(182,.000092,.23,iso))
    surface('paper',(.78,.699,.539),.75,texture=(630,.00012,.18,iso))
    surface('kraft',(.327,.169,.068),.59,texture=(540,.0004,.49,(2,1,.4)))
    surface('pine',(.021,.078,.057),.6,texture=(600,.00028,.31,(2,1,.5)))
    surface('linen',(.66,.625,.537),.84,texture=(740,.00049,.45,(1,1,1)))
    surface('stripe',(.128,.025,.02),.79,texture=(620,.0004,.45,iso))
    surface('dial',(.913,.825,.627),.47)
    surface('signal',(.654,.043,.009),.34)
    surface('coffee',(.049,.016,.005),.36,.02,.07,(421,.00052,.92,iso))
    surface('mocha',(.102,.033,.009),.38,.04,.12,(489,.00031,.78,iso))
    surface('cocoa',(.042,.011,.006),.25,0,.3,(245,.00017,.43,iso))
    surface('almond',(.634,.337,.102),.58,texture=(525,.0015,.86,iso))
    surface('butter',(.398,.098,.015),.43,0,.1,(115,.0018,.96,(1,1,3)))
    surface('toast',(.192,.036,.007),.39,0,.15,(89,.0014,.95,(1,1,2)))
    surface('custard',(.89,.69,.39),.34,0,.09,(212,.00018,.3,iso))
    for k,c in [('pilot',(1,.49,.165)),('led',(.38,.905,.707))]:
        b=surface(k,c,.24)[2]
        b.inputs['Emission Color'].default_value=(*c,1)
        b.inputs['Emission Strength'].default_value=3.4
    for k,r in [('glass',.032),('crystal',.064)]:
        n,link,b=surface(k,(.99,.997,.994),r)
        b.inputs['Transmission Weight'].default_value=1
        b.inputs['IOR'].default_value=1.51
        # Preserve Fresnel and two solid interfaces. Reduce shadow noise for caustics.
        rays=node(n,'LightPath',-200,-540)
        clear=node(n,'BsdfTransparent',156,-421)
        mix=node(n,'MixShader',364,140)
        link(rays.outputs['Is Shadow Ray'],mix.inputs[0])
        link(b.outputs[0],mix.inputs[1]);link(clear.outputs[0],mix.inputs[2])
        link(mix.outputs[0],n['Material Output'].inputs[0])
        n['Material Output'].location=(590,125)
    # Stretched calcite threads in a deep green-black limestone matrix.
    n,link,b=surface('verde',(.022,.033,.032),.225,.035,.24,(236,.00018,.53,iso))
    t=node(n,'TexCoord',-1510,612)
    vec=node(n,'VectorMath',-1320,612);vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(1.83,.67,1.4)
    link(t.outputs['Object'],vec.inputs[0])
    noise=node(n,'TexNoise',-1050,658)
    for k,v in [('Scale',2.9),('Detail',7),('Distortion',.31),('Roughness',.56)]:noise.inputs[k].default_value=v
    link(vec.outputs[0],noise.inputs[0])
    ramp=node(n,'ValToRGB',-690,685)
    el=ramp.color_ramp.elements
    el.remove(el[1]);el[0].color=(.009,.013,.014,1)
    for x,c in [(.35,(.019,.031,.03)),(.39,(.039,.046,.045)),(.401,(.139,.122,.087)),(.408,(.024,.039,.037)),(.444,(.04,.056,.05)),(.477,(.018,.027,.028)),(.568,(.008,.015,.017)),(.58,(.065,.066,.046)),(.584,(.219,.201,.154)),(.589,(.03,.041,.04)),(.62,(.022,.032,.033)),(.69,(.073,.092,.083))]:
        el.new(x).color=(*c,1)
    link(noise.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],b.inputs[0])
    M['wood']=bpy.data.materials['Oiled walnut']
    M['dark']=bpy.data.materials['Fumed walnut']
    for p in sorted(SOURCE.glob('*.png')):
        n,link,b=surface(p.stem,(.44,.34,.26),.65)
        t=node(n,'TexImage',-497,187)
        t.image=bpy.data.images.load(str(p))
        t.image.pack()
        link(t.outputs[0],b.inputs[0])

def cup(T,g=CHINA,k='ivory',size=1,full=False):
    def form(q):
        m=M[k]
        q.turn(m,[(0,.003),(.018,.003),(.019,0),(.023,0),(.024,.005),(.03,.011),(.034,.019),(.037,.031),(.038,.049),(.039,.061),(.038,.063),(.035,.0635),(.034,.062),(.033,.05),(.031,.031),(.028,.021),(.021,.014),(.013,.011),(0,.01)],n=48)
        q.ring(M['gilt'],0,0,.059,.0389,.00048)
        q.tube(m,[(.036,0,.049),(.052,0,.057),(.062,0,.05),(.061,0,.037),(.052,0,.025),(.032,0,.02)],.0044)
        if full:
            q.turn(M['mocha'],[(.033,.044),(.032,.045),(0,.045)])
            q.ring(M['butter'],0,0,.045,.03,.00145)
    return linked('Demitasse '+k+(' filled' if full else ''),form,T@scale(size),g)

def saucers(T,count=1,g=CHINA):
    def form(q):
        q.turn(M['ivory'],[(0,0),(.034,0),(.037,.002),(.059,.008),(.071,.015),(.072,.017),(.071,.019),(.066,.018),(.052,.011),(.033,.007),(0,.007)])
        q.ring(M['gilt'],0,0,.018,.0695,.00055)
    for i in range(count):linked('Limoges saucer',form,T@at(z=i*.008),g)
