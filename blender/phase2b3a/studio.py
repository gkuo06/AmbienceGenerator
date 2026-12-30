"""Phase 2B.3A | build an independent, packed Cycles edition from a recovered master."""
import bpy,bmesh,sys,math,random,json,time,hashlib
from pathlib import Path
from mathutils import Vector
from math import pi,cos,sin
R=Path(__file__).resolve().parents[2]
O=R/'artifacts/phase2b3a'
B=R/'blender/authored/phase2b3a'
T=R/'blender/source-assets/phase2b3a'
stage=sys.argv[-1]
final=stage=='final'
version=6 if final else int(stage)
rng=random.Random(335)
base=B/'recovered-2B2.blend'
bpy.ops.wm.open_mainfile(filepath=str(base))
s=bpy.context.scene
cams={k:bpy.data.objects['Camera_'+k] for k in 'ABCDEF'}
def matrices():
    return {k:[list(row) for row in c.matrix_world] for k,c in cams.items()}
before=matrices()
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
s.render.engine='CYCLES'
s.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
s.cycles.use_denoising=True
s.cycles.max_bounces=12
s.cycles.diffuse_bounces=6
s.cycles.glossy_bounces=6
s.cycles.sample_clamp_indirect=8
s.cycles.samples=256 if final else 12
s.cycles.adaptive_threshold=.008 if final else .08
s.render.resolution_percentage=100
s.render.image_settings.color_depth='16' if final else '8'
s.view_settings.exposure=.45
s.view_settings.look='AgX - Medium High Contrast'
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.14,.35,.82,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.8
initial=list(s.objects)
def mat(name,color,rough=.38,metal=0,glow=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal),('Emission Color',(*color,1)),('Emission Strength',glow)]:
        p.inputs[k].default_value=v
    return m
def bs(m):return m.node_tree.nodes.get('Principled BSDF')
def pbr(name,stem,tint,scale,rough):
    m=mat(name,tint)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    uv=n.new('ShaderNodeTexCoord');uv.location=(-1050,0)
    mp=n.new('ShaderNodeVectorMath');mp.operation='SCALE';mp.inputs['Scale'].default_value=1/scale;mp.location=(-840,0)
    link(uv.outputs['UV'],mp.inputs[0])
    for i,key in enumerate(['diff','rough','nor_gl']):
        t=n.new('ShaderNodeTexImage');t.location=(-600,380-i*400)
        t.image=bpy.data.images.load(str(T/f'{stem}_{key}_2k.jpg'),check_existing=True)
        if i:t.image.colorspace_settings.name='Non-Color'
        link(mp.outputs[0],t.inputs[0])
        if i==0:
            a=n.new('ShaderNodeMixRGB');a.blend_type='MULTIPLY';a.inputs[0].default_value=1;a.inputs[2].default_value=(*tint,1)
            link(t.outputs[0],a.inputs[1])
        elif i==1:
            a=n.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=.24;a.inputs[2].default_value=rough
            link(t.outputs[0],a.inputs[0])
        else:
            a=n.new('ShaderNodeNormalMap');a.inputs[0].default_value=.32
            link(t.outputs[0],a.inputs['Color'])
        a.location=(-275,380-i*400)
        link(a.outputs[0],bs(m).inputs[['Base Color','Roughness','Normal'][i]])
    return m
wal=pbr('Fumed walnut','dark_wood',(.64,.85,.91),1.7,.22)
oak=pbr('Oiled walnut','dark_wood',(1.38,1.64,1.55),1.4,.15)
wall=pbr('Mineral limewash','plastered_wall_02',(1,.92,.84),3,.55)
br=mat('Satin brass',(.82,.47,.14),.25,1)
bs(br).inputs['Anisotropic'].default_value=.45
iron=mat('Burnished bronze',(.042,.023,.013),.28,.76)
def glass(name,c,f):
    m=mat(name,c,.043)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    a=n.new('ShaderNodeBsdfTransparent');a.inputs[0].default_value=(*c,1)
    b=n.new('ShaderNodeMixShader');fr=n.new('ShaderNodeFresnel');fr.inputs[0].default_value=f
    bs(m).inputs['Metallic'].default_value=1
    link(fr.outputs[0],b.inputs[0]);link(a.outputs[0],b.inputs[1]);link(bs(m).outputs[0],b.inputs[2]);link(b.outputs[0],n.get('Material Output').inputs[0])
    return m
amber=glass('Honey glass | thin shell',(1,.86,.62),1.48)
window=glass('Clear winter glass',(.95,.98,1),1.37)
bulb=mat('Tungsten', (1,.51,.135),.22,0,65)
wax=mat('Ivory wax',(.92,.8,.55))
green=mat('Moss velvet',(.065,.095,.041),.76)
bs(green).inputs['Sheen Weight'].default_value=.35
paper=mat('Book block',(.72,.58,.4),.64)
def group(name):
    global col
    col=bpy.data.collections.new('Atelier | '+name);s.collection.children.link(col)
group('Joinery')
def bevel(o,r):
    mod=o.modifiers.new('Soft arris','BEVEL');mod.width=r;mod.segments=3;mod.limit_method='ANGLE';mod.harden_normals=True
def uvmap(mesh):
    uv=mesh.uv_layers.active or mesh.uv_layers.new()
    shift=rng.uniform(0,4),rng.uniform(0,4)
    ext=[max(v.co[k] for v in mesh.vertices)-min(v.co[k] for v in mesh.vertices) for k in range(3)]
    for p in mesh.polygons:
        axes=sorted(range(3),key=lambda i:abs(p.normal[i]))[:2]
        axes.sort(key=lambda i:-ext[i])
        for l in p.loop_indices:
            v=mesh.vertices[mesh.loops[l].vertex_index].co
            uv.data[l].uv=tuple(v[k]+shift[i] for i,k in enumerate(axes))
def obj(name,mesh,p):
    o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.location=p;return o
cache={}
def form(name,m,p,d,kind='box',r=0):
    key=m,d,kind
    if key not in cache:
        me=bpy.data.meshes.new(name);bm=bmesh.new()
        if kind=='box':bmesh.ops.create_cube(bm,size=1)
        elif kind=='ball':bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=.5)
        else:bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=.5,radius2=.5,depth=1)
        bmesh.ops.scale(bm,vec=Vector(d),verts=list(bm.verts))
        bm.to_mesh(me);bm.free();me.update();me.materials.append(m)
        if kind!='box':
            for f in me.polygons:f.use_smooth=kind=='ball' or abs(f.normal.z)<.01
        if m in (wal,oak,wall):uvmap(me)
        cache[key]=me
    o=obj(name,cache[key],p)
    if r:bevel(o,r)
    return o
def box(name,m,x,y,z,a,b,c,r=.003):return form(name,m,(x,y,z),(a,b,c),'box',r)
def cyl(name,m,x,y,z,r,h):return form(name,m,(x,y,z),(2*r,2*r,h),'tube',min(r*.12,h*.12))
def ball(name,m,x,y,z,r,h=None):return form(name,m,(x,y,z),(2*r,2*r,h or 2*r),'ball')
def light(name,p,w,c,size,target=None,height=None):
    l=bpy.data.lights.new(name,'AREA' if target else 'POINT');l.energy=w;l.color=c
    o=obj(name,l,p)
    if target:
        l.shape='RECTANGLE';l.size=size;l.size_y=height or size
        o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    else:l.shadow_soft_size=size
    return o
warm=(1,.57,.295);gold=(1,.41,.115);blue=(.24,.50,1)
for o in initial:
    if o.type=='LIGHT':o.hide_render=True
    if o.name.startswith('Static volume'):
        o.scale.z*=1.85;o.location.z+=.09
        for n in o.active_material.node_tree.nodes:
            if n.type=='MATH' and n.inputs[1].default_value==21:n.inputs[1].default_value=105
    if o.type!='MESH' or not o.name.split('_')[-1].isdigit() or not o.active_material:continue
    name=o.active_material.name
    if not name[-3:].isdigit():continue
    i=int(name[-3:]);x,y,z=o.location
    if o.name.startswith('Lighting_') or i in (14,15):o.hide_render=True;continue
    if o.name.startswith('Exterior'):continue
    m={0:window,1:wall,16:wal,19:wal,20:oak,21:br,26:green,27:paper}.get(i)
    if i==39 and z<1.1:
        o.hide_render=True;continue
    if i==19 and o.name.startswith('Furniture'):m=oak
    if m:
        if m in (wal,oak,wall) and len(o.data.vertices)<500:
            o.data=o.data.copy()
            for v in o.data.vertices:v.co*=o.scale
            o.scale=(1,1,1);o.data.update();uvmap(o.data)
            if min(o.dimensions)>.025:bevel(o,.004)
        o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
    if 30<=i<=37:bevel(o,.003)
group('Parquet')
floors=[pbr('Walnut parquet %d'%i,'dark_wood',(.78*f,1.1*f,1.18*f),1.34,.12) for i,f in enumerate([.65,.85,1,1.22,1.44])]
# 6:1 herringbone. One mesh of individually chamfered boards, grain following each long axis.
def parquet(level,lo,hi):
    verts=[];faces=[];uv=[];ids=[]
    w=.135;n=6
    for j in range(-14,15):
        for k in range(-47,48):
            for side in [0,1]:
                a=(j*n+k+(n+.5 if side else n/2))*w;b=(j*n-k+(n/2 if side else .5))*w
                x=(a-b)*.70710678;y=(a+b)*.70710678
                if abs(x)>7.55 or not lo-.55<y<hi+.55:continue
                ang=pi/4+side*pi/2
                start=len(verts);u=rng.random();v=rng.random();idx=rng.randrange(5)
                for h in [-.02,0]:
                    for q,t in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                        dx=q*(w*n-.0011)/2;dy=t*(w-.0011)/2
                        verts.append((x+dx*cos(ang)-dy*sin(ang),y+dx*sin(ang)+dy*cos(ang),level+h))
                        uv.append(((dx+u)/1.34,(dy+v)/1.34))
                for face in [(4,5,6,7),(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
                    faces.append(tuple(start+l for l in face));ids.append(idx)
    me=bpy.data.meshes.new('Laid parquet');me.from_pydata(verts,[],faces);me.update()
    for m in floors:me.materials.append(m)
    layer=me.uv_layers.new()
    for p,i in zip(me.polygons,ids):
        p.material_index=i
        for l in p.loop_indices:layer.data[l].uv=uv[me.loops[l].vertex_index]
    bevel(obj('Herringbone',me,(0,0,0)),.00065)
parquet(0,-6,6);parquet(3.3,5.15,9.15)

group('Practical lights')
for x in [-1.705,2.155]:
    for y in [-2.8,.5]:
        # Pair hung in the entrance sightline, separate downlight for each table
        X=x*.87 if y<0 else x
        Y=-1.8 if y<0 else y
        z=3.22 if y<0 else 3.58
        cyl('Cord',iron,X,Y,(7+z)/2,.009,7-z)
        for dz,r,h in [(.255,.056,.06),(.203,.082,.013),(.29,.029,.05),(.135,.037,.12),(.081,.043,.012)]:
            cyl('Turned socket',br,X,Y,z+dz,r,h)
        ball('Amber globe',amber,X,Y,z,.239)
        ball('Pear bulb',bulb,X,Y,z,.042,.125)
        cyl('Collar',br,X,Y,z+.063,.023,.037)
        light('Pendant', (X,Y,z),78,warm,.056)
        light('Table pool',(X,Y,z-.28),55,warm,.38,(x,y,.8)).data.spread=1.02
        cyl('Votive',amber,x,y+.15,.89,.061,.175)
        ball('Flame',bulb,x,y+.15,.991,.009,.046)
        light('Candle',(x,y+.15,1),3,gold,.027)
for x,y,z in [(i-.205,6.22,4.71) for i in [2.75,-.95,-4.65]]+[(-5.167,-4.13,1.25)]:
    light('Reading light',(x,y,z-.055),9,warm,.27,(x,y,z-.57),.115)
group('Library')
for X,Y,Z,W,H,N in [(x,5.72,0,2.33 if x<0 else 1.59,2.88,5) for x in [-5.35,-2.95,2.57,4.22]]+[(i*2.22-5.55,8.87,3.3,2.14,3.1,6) for i in range(6)]:
    for side in [-1,1]:
        x=X+side*(W/2-.035)
        box('Fluted stile',oak,x,Y-.225,Z+H/2,.046,.042,H)
        box('Inlay',br,x,Y-.248,Z+H/2,.005,.004,H,.001)
    for k in range(N):
        z=Z+.2+k*(H-.3)/N
        box('Lipping',wal,X,Y-.247,z,W,.04,.053)
        if k%2==0:
            light('Concealed shelf',(X,Y-.335,z+.39),4*W,gold,W*.81,(X,Y-.15,z+.14),.035)
    for h,d,r in [(0,.59,.07),(.06,.64,.045),(.1,.68,.04)]:
        box('Cornice',wal,X,Y,Z+H+h,W+.045,d,r,.009)
    light('Library wash',(X,Y-.53,Z+H-.075),15,warm,W*.65,(X,Y-.18,Z+H-1.3),.08)
for z in [3.07,3.24,4.29]:
    cyl('Gallery edge',br,-.865,5.036,z,.017,12.27).rotation_euler.y=pi/2
for i in range(47):
    for z in (3.46,4.23):cyl('Ferrule',br,-6.9+.26*i,5.125,z,.024,.055)
for i in range(18):
    y=-.45+(i+.5)*5.6/18;h=(i+1)*3.3/18
    box('Stair nosing',br,6.08,y-.158,h-.014,1.61,.015,.012,.002)
    if i%2:
        L=1+(y+.47)*3.3/5.595-h
        cyl('Baluster',br,5.27,y,h+L/2,.016,L)
for x in [-6.91,6.91]:
    for z,w,h in [(6.72,.2,.18),(6.59,.14,.075),(6.55,.09,.035)]:
        box('Crown',wal,x,1.5,z,w,15,h,.01)
for y in [-1.4,-.2,.95,2.1]:
    light('Bar task',(-6.28,y,2.77),12,warm,.17,(-6.76,y,1.72),.86)
light('Plinth',(-4.608,-.34,.125),9,gold,.042,(-4.38,-.34,0),4.38)
group('Picture lights')
for o in initial:
    if o.name.startswith('Decorations_') and o.location.z>3.5 and o.location.x>6.8:
        x,y,z=o.location
        for sign in [-1,1]:
            box('Gilded frame',br,6.875,y+sign*.36,z,.047,.036,1.07)
            box('Gilded frame',br,6.875,y,z+sign*.524,.047,.76,.035)
        cyl('Wall plate',br,6.96,y,z+.83,.098,.09).rotation_euler.y=pi/2
        box('Bracket',br,6.81,y,z+.83,.36,.025,.025)
        cyl('Picture light',br,6.64,y,z+.77,.045,.58).rotation_euler.x=pi/2
        light('Picture pool',(6.64,y,z+.717),11,warm,.45,(6.9,y,z),.046)
group('Twilight')
for y in [-4.25,-1.3,1.4,4.35]:
    light('Blue hour',(-6.92,y,4.45),195,blue,2,(-1,y,.4),3)
light('South sky',(0,-5.8,3.8),490,blue,11,(0,3,1.1),4)
for x,y in [(-10,0),(0,-10)]:
    light('Snow light',(x,y,10),1950,blue,14,(x,y,0),14)
group('Firelight')
light('Coal bed',(0,5.45,.52),46,gold,.29)
light('Hearth spill',(0,5.12,.77),55,(1,.32,.075),.32)
light('Mantel graze',(0,4.88,2.9),22,warm,1.9,(0,5.61,1.7),.16)
light('Reflected warmth',(0,3.3,2.65),36,(1,.79,.61),2.6,(0,5.45,.9),1.8)
if version>=2:
    # Cut the upper boards flush to the balcony edge.
    for o in s.objects:
        if o.name.startswith('Herringbone'):
            bm=bmesh.new();bm.from_mesh(o.data)
            for axis,cut,normal in [(0,7,1),(0,-7,-1),(1,9.15 if o.name.endswith('001') else 6,1),(1,5.15 if o.name.endswith('001') else -6,-1)]:
                p=[0,0,0];p[axis]=cut;d=[0,0,0];d[axis]=normal
                bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=p,plane_no=d,clear_outer=True)
            bm.to_mesh(o.data);bm.free()
        if o.type=='LIGHT':
            for key,mult in [('Pendant',.61),('Table pool',.38),('Concealed',.6),('Coal',.37),('Hearth spill',.46),('Blue hour',.58),('South sky',.4),('Library wash',.53),('Mantel',.48),('Candle',.74)]:
                if o.name.startswith(key):o.data.energy*=mult
        if o.name.startswith('Static volume'):
            o.scale.x*=1.78;o.scale.y*=1.4;o.location.z-=.068
            o.rotation_euler.y=rng.uniform(-.27,.27)
            for n in o.active_material.node_tree.nodes:
                if n.type=='MATH' and n.inputs[1].default_value==105:n.inputs[1].default_value=205
                if n.type=='TEX_NOISE':n.inputs['Scale'].default_value=8
    group('Salon prints')
    for j,(y,z,w) in enumerate([(1.76,3.45,1.86),(4.12,4.78,1.38)]):
        m=mat('Landscape '+str(j),(.4,.24,.12),.67)
        if (T/f'print{j}.jpg').exists():
            tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(T/f'print{j}.jpg'))
            m.node_tree.links.new(tex.outputs[0],bs(m).inputs[0])
        h=w*.74
        art=box('Canvas',m,6.94,y,z,.024,w,h,0)
        uv=art.data.uv_layers.new()
        for l in art.data.loops:
            v=art.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(.5-v.y/w,.5+v.z/h)
        for k in [-1,1]:
            for off,thick,M in [(0,.035,br),(.05,.069,wal),(.09,.025,br)]:
                box('Frame',M,6.91,y+k*(w/2+off),z,.092,thick,h+2*off)
                box('Frame',M,6.91,y,z+k*(h/2+off),.092,w+2*off,thick)
        top=z+h/2+.37
        cyl('Backplate',br,6.96,y,top,.107,.104).rotation_euler.y=pi/2
        box('Arm',br,6.767,y,top,.4,.028,.028)
        cyl('Shade',br,6.55,y,top,.062,w*.62).rotation_euler.x=pi/2
        box('Diffuser',bulb,6.55,y,top-.057,.071,w*.59,.012)
        light('Wash',(6.55,y,top-.078),22,warm,.084,(6.92,y,z),w*.6)
    group('Polished accents')
    for i in range(5):
        x=5.19;y=4.98-i*.98;h=2.68-i*.56
        for dy in (-.4,.4):box('Wainscot',wal,x,y+dy,h/2+.07,.046,.042,h)
        for z in [.15,h]:box('Wainscot',wal,x,y,z,.046,.84,.046)
    for x in [-2.36,2.39]:
        y=5.285
        cyl('Stem',br,x,y,.96,.017,.41)
        cyl('Foot',br,x,y,.79,.09,.03)
        silk=mat('Pleated parchment',(1,.59,.22),.6,0,2.65)
        cyl('Silk',silk,x,y,1.18,.134,.178)
        for h in [1.09,1.27]:cyl('Binding',br,x,y,h,.138,.01)
        light('Library lamp',(x,y,1.059),6,gold,.074)
    for x in [-1.705,2.155]:
        for y in [-2.8,.5]:
            X=x*.87 if y<0 else x;Y=-1.8 if y<0 else y;z=3.22 if y<0 else 3.58
            cyl('Drop',br,X,Y,(7+z)/2,.011,7-z)
            for i in range(6):cyl('Knurl',br,X,Y,z+.108+i*.013,.041,.005)
            for j in range(20):
                a=j*pi/10
                cyl('Reed',amber,x+.063*cos(a),y+.15+.063*sin(a),.887,.004,.166)
            for h in [.818,.969]:cyl('Lip',br,x,y+.15,h,.063,.004)
    group('Botanical accents')
    def rod(a,b,r,m):
        a,b=Vector(a),Vector(b)
        o=form('Branch',m,(a+b)*.5,(r,r,(b-a).length),'tube')
        o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    leaf=[mat('Laurel',c,.38) for c in [(.035,.082,.009),(.105,.19,.028),(.16,.23,.04)]]
    ceramic=mat('Glazed umber',(.035,.019,.012),.17,.27)
    petals=[mat('Heather',c,.58) for c in [(.86,.23,.21),(.62,.068,.082),(.96,.5,.36)]]
    def posy(x,y,z):
        ball('Bud vase',ceramic,x,y,z+.081,.081,.161)
        cyl('Neck',br,x,y,z+.159,.042,.035)
        for i in range(19):
            a=i*2.4;r=.14*(i/19)**.5
            p=(x+r*cos(a),y+r*sin(a),z+.324-r*.45+rng.uniform(-.03,.03))
            rod((x,y,z+.12),p,.0035,leaf[0])
            ball('Leaf',rng.choice(leaf),p[0],p[1],p[2]-.047,.018,.081).rotation_euler=(.84,0,a)
            for j in range(6):
                t=j*pi/3
                ball('Petal',rng.choice(petals),p[0]+.017*cos(t),p[1]+.017*sin(t),p[2]+rng.uniform(-.009,.009),.014,.022)
    for x in [-1.705,2.155]:
        for y in [-2.8,.5]:posy(x+.13,y-.046,.8)
    posy(-4.85,1.54,1.146)
    for x,y,z in [(-3.97,5.3,2.9),(3.47,5.3,2.9),(-6.29,-1.13,2.95),(-3.37,8.49,6.4),(3.32,8.49,6.4)]:
        for j in range(6):
            p=(x,y,z);L=rng.uniform(.39,1.18)
            for k in range(10):
                a=j*2.4+k*.55
                q=(x+.19*sin(a),y-.12-.05*cos(a),z+.072-L*(k/10)**1.45)
                rod(p,q,.005,leaf[0]);p=q
                form('Trailing leaf',rng.choice(leaf),q,(.087,.031,.186),'ball').rotation_euler=(rng.uniform(.1,1.13),sin(a),a)
    light('Aisle bounce',(0,4.66,2.75),54,warm,1.52,(0,-1,0),.45)
    light('Counter reflected',(-3.7,-.3,3.7),46,warm,2,(-5.23,-.3,1),.4)
    light('Stair graze',(4.83,3.25,3.21),39,warm,.38,(5.2,3.8,1.25),1.36)
if version>=3:
    group('Final accents')
    for o in list(s.objects):
        x,y,z=o.location
        if o.type=='LIGHT':
            if o.name.startswith('Aisle bounce'):
                o.data.energy=27;o.data.size=2.9;o.data.size_y=1.65;o.data.specular_factor=.11
            if o.name.startswith('Wash'):o.data.energy=11
            if o.name.startswith('Picture pool'):o.data.energy=5
            if o.name.startswith('Snow light'):o.data.energy=3050
            if o.name.startswith('Library lamp'):o.data.energy=4
        if o.name.startswith('Wainscot'):o.hide_render=True
        if o.name.startswith(('Stem','Foot','Silk','Binding','Library lamp')) and abs(x)<3 and y>5 and z<1.5:
            o.location.z+=.312
        if o.name.startswith('Static volume'):
            o.scale.z*=rng.uniform(.73,1.19)
            o.rotation_euler.y+=rng.uniform(-.17,.17)
        if o.name.startswith('Furniture_') and abs(z-.845)<.005 and abs(y+2.65)<.002:o.hide_render=True
        if o.name.startswith(('Votive','Reed','Lip','Candle','Flame')) and x<0 and z<1.1 and y<1:
            o.location.x-=.205
        if o.name.startswith('Furniture_') and x<0 and abs(x+1.705)<.01 and .84<z<.95:o.location.x-=.205
        if o.name.startswith(('Petal','Leaf','Neck','Bud vase','Branch')) and abs(x+1.575)<.22 and z<1.17 and y<1:
            o.location.x-=.045
        if o.name.startswith('Furniture_') and abs(x-.19)<.02 and abs(y-4.04)<.02:
            if o.active_material==green:o.hide_render=True
            elif o.active_material==paper:o.location.z-=.002
    # Shaped wall panels under the stair, below the actual tread profile
    for i in range(5):
        y=4.86-i*.96;h=2.655-i*.55
        for dy in [-.407,.407]:box('Panel stile',wal,5.252,y+dy,(h+.117)/2,.046,.042,h-.117)
        for z in [.125,h]:box('Panel rail',wal,5.252,y,z,.046,.84,.04)
    for x in [-2.36,2.39]:
        box('Lamp ledge',wal,x,5.29,1.073,.46,.38,.052,.01)
        box('Fine edge',br,x,5.098,1.069,.46,.009,.008,.002)
        for j in range(32):
            a=j*pi/16
            cyl('Seam',wax,x+.134*cos(a),5.285+.134*sin(a),1.492,.002,.172)
    # Cloth micro-relief
    n=green.node_tree.nodes;link=green.node_tree.links.new
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=220;noise.inputs['Detail'].default_value=2
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.46;bump.inputs['Distance'].default_value=.0018
    link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs(green).inputs['Normal'])
    noise.location=(-650,-250);bump.location=(-380,-220)
    cloth=mat('Forest bookcloth',(.016,.06,.036),.52)
    for z in [.559,.603]:
        box('Book board',cloth,.19,4.04,z,.242,.343,.008,.002).rotation_euler.z=-.15
    def bookpart(m,u,v,w,d,z,h):
        box('Tooling',m,.19+u*cos(.15)+v*sin(.15),4.04+v*cos(.15)-u*sin(.15),z,w,d,h,.00045).rotation_euler.z=-.15
    bookpart(cloth,-.119,0,.013,.339,.049+.53,.051)
    for sign in (-1,1):
        bookpart(br,sign*.102,0,.0018,.302,.6073,.0009)
        bookpart(br,0,sign*.151,.206,.0018,.6073,.0009)
        for vv in [.129,.135]:bookpart(br,-.12,sign*vv,.014,.003,.58,.05)
    for i in range(6):
        bookpart(br,0,.045-i*.008,.083 if i%2 else .067,.002,.6075,.0008)
    # Recessed candle glass and glints at grazing angles
    for m,power in [(amber,.29)]:
        bs(m).inputs['Emission Color'].default_value=(1,.38,.061,1)
        bs(m).inputs['Emission Strength'].default_value=power
    for x in [-1.705,2.155]:
        for y in [-2.8,.5]:
            X=x*.87 if y<0 else x;Y=-1.8 if y<0 else y;z=3.22 if y<0 else 3.58
            light('Globe bounce',(X,Y-.35,z+.34),2.2,gold,.26,(X,Y,z),.04)
            cyl('Socket band',br,X,Y,z+.21,.079,.023)
    for i in range(4):
        x=-4.96+i*3.27
        light('Rail polish',(x,4.68,4.86),9,warm,.65,(x,5.126,3.42),.09)
    for x in [-3.85,3.73]:
        light('Uplight',(x,4.73,2.96),8,warm,.45,(x,4.9,3.64),.085)
    # Cool rim through the joinery and an amber indirect pool at the fire
    light('Cabinet edge',(-4.55,-.37,.084),6,gold,.022,(-4.36,-.37,0),4.4)
    light('Hearth return',(0,4.96,.9),12,(1,.42,.14),1.13,(0,2.18,.05),.14)
    s.view_settings.exposure=.34
if version>=4:
    group('Glass and finish')
    for m in (amber,window):
        nodes=m.node_tree.nodes;link=m.node_tree.links.new
        mix=next(n for n in nodes if n.type=='MIX_SHADER')
        geo=nodes.new('ShaderNodeNewGeometry')
        outside=nodes.new('ShaderNodeMixShader')
        link(geo.outputs['Backfacing'],outside.inputs[0])
        link(mix.outputs[0],outside.inputs[1])
        link(next(n for n in nodes if n.type=='BSDF_TRANSPARENT').outputs[0],outside.inputs[2])
        link(outside.outputs[0],nodes.get('Material Output').inputs[0])
        bs(m).inputs['Emission Strength'].default_value=.135 if m==amber else 0
        mix.location=(220,0);geo.location=(200,400);outside.location=(510,0);nodes.get('Material Output').location=(760,0)
    for o in list(s.objects):
        if o.name.startswith('Furniture_') and abs(o.location.x-.196)<.002 and abs(o.location.y-4.032)<.002:o.hide_render=True
        if o.name.startswith('Diffuser'):o.active_material=mat('Opal', (1,.61,.25),.34,0,6)
        if o.name.startswith('Silk'):bs(o.active_material).inputs['Emission Strength'].default_value=1.21
        if o.name.startswith('Globe bounce'):o.data.energy=1.4
        if o.name.startswith('Wainscot'):o.hide_viewport=True
        if o.type=='LIGHT' and o.name.startswith('Aisle bounce'):o.data.energy=19
    box('Deckle edges',paper,.19,4.04,.581,.23,.331,.037,.002).rotation_euler.z=-.15
    foam=mat('Crema',(.33,.126,.04),.36)
    cyl('Crema',foam,-.23,4.15,.6882,.054,.0003)
    cyl('Espresso',mat('Roast',(.048,.015,.005),.23),-.23,4.15,.6885,.049,.00032)
    for i in range(31):
        t=rng.uniform(.1,1.8)
        ball('Bubble',foam,-.23+.048*cos(t),4.15+.048*sin(t),.6888,rng.uniform(.0005,.0015))
    for x in [-1.705,2.155]:
        for y in [-2.8,.5]:
            X=x*.87 if y<0 else x;Y=-1.8 if y<0 else y;z=3.22 if y<0 else 3.58
            cyl('Socket neck',br,X,Y,z+.16,.027,.18)
            for i in range(8):
                a=i*pi/4
                ball('Fastener',br,X+.078*sin(a),Y+.078*cos(a),z+.21,.006)
    # Restrain the blue cast on the hearth upholstery
    light('Reader bounce',(1.19,2.67,1.76),8,(1,.73,.51),.84,(1.6,3.5,.65),.7)
if version>=5:
    group('Snowfall')
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
    bm.verts.index_update()
    template=[v.co.copy() for v in bm.verts];faces=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free()
    verts=[];polys=[]
    for j in range(3700):
        p=Vector((rng.uniform(-13,-7.7),rng.uniform(-5,7),rng.uniform(.25,8)))
        r=rng.uniform(.003,.011);offset=len(verts)
        verts.extend(p+v*r for v in template);polys.extend(tuple(offset+v for v in face) for face in faces)
    me=bpy.data.meshes.new('Suspended crystals');me.from_pydata(verts,[],polys);me.update()
    me.materials.append(mat('Ice',(.58,.77,1),.61,0,.62))
    obj('Snow | west court',me,(0,0,0))
    group('Fire and glass')
    for x in [-1.705,2.155]:
        for y in [-2.8,.5]:
            cx=x-.205 if x<0 else x
            cyl('Cast base',br,cx,y+.15,.815,.062,.027)
            cyl('Beeswax',mat('Warm beeswax',(1,.62,.24),.5,0,.46),cx,y+.15,.871,.046,.097)
            X=x*.87 if y<0 else x;Y=-1.8 if y<0 else y;z=3.22 if y<0 else 3.58
            for sign in [-1,1]:
                lamp=light('Glass catchlight',(X+sign*.45,Y-.16,z+.14),1.7,(1,.64,.28),.044,(X,Y,z),.23)
                lamp.visible_camera=False
    for o in list(s.objects):
        if o.name.startswith('Static volume'):
            o.scale.x*=1.17
            if abs(o.location.x)<.28:
                o.scale.z*=1.21;o.location.z+=.034
    for o in initial:
        if o.hide_render:o.hide_viewport=True
if version>=6:
    group('Porcelain and bindings')
    china=mat('Bone china',(.88,.84,.73),.19)
    def lathe(profile,name):
        me=bpy.data.meshes.new(name)
        v=[];f=[]
        for r,h in profile:
            for j in range(64):
                a=j*pi/32;v.append((r*cos(a),r*sin(a),h))
        for j in range(len(profile)-1):
            for i in range(64):
                a=j*64+i;b=j*64+(i+1)%64;f.append((a,b,b+64,a+64))
        me.from_pydata(v,[],f);me.update();me.materials.append(china);me.materials.append(br)
        for face in me.polygons:
            face.use_smooth=True
            if face.index//64==6:face.material_index=1
        return me
    cup=lathe([(.001,.021),(.034,.021),(.036,.026),(.042,.031),(.053,.047),(.059,.074),(.064,.131),(.064,.134),(.062,.136),(.060,.134),(.056,.113),(.055,.096),(.001,.096)],'Gilt cup')
    dish=lathe([(.001,.001),(.056,.001),(.058,.004),(.084,.009),(.101,.017),(.106,.022),(.106,.025),(.104,.026),(.089,.021),(.06,.015),(.001,.015)],'Saucer')
    for o in initial:
        if o.name.startswith('Static volume'):
            for n in o.active_material.node_tree.nodes:
                if n.type=='MATH':
                    for inp in n.inputs[:2]:
                        if inp.is_linked:continue
                        for old,new in [(205,68),(1650,1380),(500,410),(.22,.52),(.12,.176)]:
                            if abs(inp.default_value-old)<.0001:inp.default_value=new
                if n.type=='TEX_NOISE':n.inputs['Scale'].default_value=5
            o.scale.y*=.82
        if o.name.startswith('Furniture_') and o.active_material and o.active_material.name.endswith('028'):
            x,y,z=o.location
            for baseZ in [.555,.8,4.1]:
                dz=z-baseZ
                if abs(dz-.074)<.0001 or abs(dz-.012)<.0001:
                    o.hide_render=True;o.hide_viewport=True
                    obj('Porcelain',cup if dz>.04 else dish,(x,y,baseZ))
                elif abs(dz-.075)<.0001:
                    for poly in o.data.polygons:poly.use_smooth=True
                    o.material_slots[0].link='OBJECT';o.material_slots[0].material=china
    for o in list(s.objects):
        if o.name.startswith(('Canvas','Frame','Backplate','Arm','Shade','Diffuser','Wash')) and o.location.x>6.4 and o.location.y>1:
            o.location.z+=.33
        if o.name.startswith('Coal bed'):o.data.energy=11
    for x in [-1.705,2.155]:
        for y in [-2.8,.5]:
            X=x-.5625;Y=y-.18
            for h in [.804,.854]:box('Cloth cover',cloth,X,Y,h,.253,.356,.008).rotation_euler.z=-.13
            box('Spine',cloth,X-.121,Y+.015,.83,.013,.356,.056).rotation_euler.z=-.13
            for i in range(4):
                box('Book stamp',br,X+.002*i,Y+.018*i,.8584,.077 if i%2 else .052,.003,.0007,.0003).rotation_euler.z=-.13
    cinders=mat('Glowing embers',(1,.126,.018),.8,0,9)
    for v in dish.vertices:
        if abs(v.co.z-.015)<.0001:v.co.z=.021
    for i in range(61):
        x=rng.uniform(-.59,.62);y=rng.uniform(5.26,5.57);z=rng.uniform(.316,.358)
        ball('Coal spark',cinders,x,y,z,rng.uniform(.001,.004))
# REVISION
bpy.context.view_layer.update()
assert before==matrices()
s.render.image_settings.file_format='PNG'
s.render.use_file_extension=True
s.render.use_persistent_data=True
s.render.film_transparent=False
s.render.resolution_x=1920;s.render.resolution_y=1080;s.camera=cams['A']
s.render.filepath='//entrance.png'
if final:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(B/'Winter-Cafe-2B3A.blend'))
report={'stage':stage,'blender':bpy.app.version_string,'devices':[d.name for d in prefs.devices if d.use],'baseSHA256':hashlib.sha256(base.read_bytes()).hexdigest(),'poses':before,'objects':len(s.objects),'lights':sum(o.type=='LIGHT' and not o.hide_render for o in s.objects),'views':{}}
for key,w,h in [('A',1920,1080),('D',1440,900)]:
    s.camera=cams[key];s.render.resolution_x=w if final else w//2;s.render.resolution_y=h if final else h//2
    path=O/(f'cycles-{key}-{w}x{h}.png' if final else f'v{stage}-{key}.png')
    s.render.filepath=str(path);start=time.time()
    bpy.ops.render.render(write_still=True)
    report['views'][key]=dict(seconds=time.time()-start,samples=s.cycles.samples,lens=s.camera.data.lens,verticalSensor=s.camera.data.sensor_height)
    (O/f'{stage}.json').write_text(json.dumps(report,indent=2))
