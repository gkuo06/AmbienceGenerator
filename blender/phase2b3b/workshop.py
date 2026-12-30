"""Metre-scale joinery tools. Reuse mesh data for different placements."""
import bpy, math, random, sys
from math import pi, sin, cos, sqrt, exp, atan2
from mathutils import Matrix, Vector
from preflight import SRC, read, OUT

TAU=pi*2
rng=random.Random(read(OUT/'asset-manifest.v1.json')['seed'])
rand=rng.uniform
V=Vector
def axis(a,k='Z'):
    return Matrix.Rotation(a,4,k)
def at(x=0,y=0,z=0,a=0):
    return Matrix.Translation((x,y,z)) @ axis(a)
def scale(x,y=None,z=None):
    return Matrix.Diagonal((x,x if y is None else y,x if z is None else z,1))
def signpow(x,p):
    return math.copysign(abs(x)**p,x)
def blend(a,b,u):
    return a+(b-a)*u
def bell(v):
    return exp(-v*v)
def ease(x):
    return x*x*(3-2*x)
I=Matrix.Identity(4)
root=None
groups={}
def place(name,mesh,pose=I,category='Small objects'):
    global root
    if root is None:
        root=bpy.data.collections.new('3B | The furnished cafe')
        bpy.context.scene.collection.children.link(root)
    if category not in groups:
        groups[category]=bpy.data.collections.new('3B | '+category)
        root.children.link(groups[category])
    obj=bpy.data.objects.new(name,mesh)
    groups[category].objects.link(obj)
    obj.matrix_world=pose
    return obj

def mat(name,c,r=.4,metal=0):
    m=bpy.data.materials.new('3B / '+name)
    m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1)
    b.inputs['Roughness'].default_value=r
    b.inputs['Metallic'].default_value=metal
    m.diffuse_color=(*c,1)
    return m
def tree(m):
    return m.node_tree.nodes,m.node_tree.links.new,m.node_tree.nodes['Principled BSDF']
def node(n,kind,x,y):
    a=n.new('ShaderNode'+kind)
    a.location=(x,y)
    return a
def photo(m,name,pos,data=False):
    n,link,b=tree(m)
    a=node(n,'TexImage',*pos)
    a.image=bpy.data.images.load(str(SRC/name),check_existing=True)
    if data:a.image.colorspace_settings.name='Non-Color'
    return a
def grain(name,c,r,freq=300,d=.00048,strength=.22):
    m=mat(name,c,r)
    n,link,b=tree(m)
    t=node(n,'TexCoord',-890,0)
    noise=node(n,'TexNoise',-670,0)
    noise.inputs['Scale'].default_value=freq
    noise.inputs['Detail'].default_value=3.5
    link(t.outputs['Object'],noise.inputs[0])
    bump=node(n,'Bump',-280,-240)
    bump.inputs['Strength'].default_value=strength
    bump.inputs['Distance'].default_value=d
    link(noise.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],b.inputs['Normal'])
    a=node(n,'MixRGB',-290,140)
    a.inputs[1].default_value=(*(v*.62 for v in c),1)
    a.inputs[2].default_value=(*(v*1.35 for v in c),1)
    link(noise.outputs[0],a.inputs[0])
    link(a.outputs[0],b.inputs[0])
    return m
def cloth(name,tint):
    m=mat(name,tint,.78)
    n,link,b=tree(m)
    uv=node(n,'TexCoord',-1360,0)
    k=node(n,'VectorMath',-1100,0)
    k.operation='MULTIPLY'
    k.inputs[1].default_value=(2.3/.315,2.3/.39,1)
    link(uv.outputs['UV'],k.inputs[0])
    for i,t in enumerate(['diff','rough','nor_gl']):
        img=photo(m,'wool_boucle_'+t+'_2k.jpg',(-830,350-i*400),i!=0)
        link(k.outputs[0],img.inputs[0])
        if i==0:
            mix=node(n,'MixRGB',-410,280)
            mix.inputs[0].default_value=.114
            mix.inputs[1].default_value=(*(v*.375 for v in tint),1)
            link(img.outputs[0],mix.inputs[2])
            link(mix.outputs[0],b.inputs[0])
        elif i==1:
            link(img.outputs[0],b.inputs['Roughness'])
        else:
            a=node(n,'NormalMap',-340,-410)
            a.inputs['Strength'].default_value=.38
            link(img.outputs[0],a.inputs['Color'])
            link(a.outputs[0],b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value=.27
    b.inputs['Sheen Roughness'].default_value=.67
    return m
def oiled(name,tint):
    m=bpy.data.materials['Oiled walnut'].copy()
    m.name='3B / '+name
    n,link,b=tree(m)
    mix=next(i for i in n if i.type=='MIX_RGB')
    mix.inputs[2].default_value=(*tint,1)
    b.inputs['Coat Weight'].default_value=.22
    b.inputs['Coat Roughness'].default_value=.26
    return m
def printmat(name,file,color,gilt=False):
    m=mat(name,color,.31 if gilt else .76,.82 if gilt else 0)
    n,link,b=tree(m)
    t=photo(m,file,(-730,60),True)
    if gilt:
        p=node(n,'BsdfTransparent',-70,-550)
        a=node(n,'MixShader',330,200)
        link(t.outputs[0],a.inputs[0])
        link(b.outputs[0],a.inputs[1])
        link(p.outputs[0],a.inputs[2])
        link(a.outputs[0],n.get('Material Output').inputs[0])
        n.get('Material Output').location=(600,230)
    else:
        a=node(n,'MixRGB',-360,200)
        a.inputs[1].default_value=(.048,.024,.017,1)
        a.inputs[2].default_value=(*color,1)
        link(t.outputs[0],a.inputs[0])
        link(a.outputs[0],b.inputs[0])
    return m
def init():
    global brass,bronze,wal,woods,cream,chin,ink,pages,gilt,cover,printed,pipe,linen,velvet,clay,soil
    brass=bpy.data.materials['Satin brass']
    bronze=bpy.data.materials['Burnished bronze']
    wal=bpy.data.materials['Fumed walnut']
    woods=[oiled('Steam bent %d'%i,(k*1.65,k*1.43,k*1.05)) for i,k in enumerate([.72,.92,1.08,1.28,1.49])]
    cream=mat('Porcelain / celadon white',(.86,.78,.64),.145)
    chin=mat('Porcelain / ivory',(.94,.86,.738),.16)
    ink=mat('Blackened nickel',(.043,.024,.016),.23,.63)
    pages=grain('Rag paper',(.74,.57,.34),.79,197)
    gilt=printmat('Foil / catalogue','spines.png',(.94,.54,.153),True)
    cover=printmat('Foil / winter herbarium','gilt.png',(.97,.62,.205),True)
    printed=printmat('Letterpress / section VIII','winter.png',(.86,.718,.502))
    pipe=grain('Flax cord',(.372,.243,.137),.63)
    linen=cloth('Barley boucle',(.94,.68,.476))
    velvet=cloth('Loden boucle',(.49,.48,.289))
    clay=grain('Smoked earthenware',(.204,.073,.032),.54,100)
    soil=grain('Potting compost',(.032,.018,.006),.9,100,.009,.85)

class Piece:
    def __init__(self,name):
        self.name=name
        self.verts=[];self.uv=[];self.faces=[];self.indices=[];self.smooth=[];self.mats=[]
    def rows(self,m,grid,uv=None,T=None,smooth=True,flip=False):
        if m not in self.mats:self.mats.append(m)
        idx=self.mats.index(m)
        start=len(self.verts)
        width=len(grid[0])
        for i,row in enumerate(grid):
            for j,p in enumerate(row):
                self.verts.append(p if T is None else T@V(p))
                self.uv.append(uv[i][j] if uv is not None else (p[0],p[1]+p[2]))
                if i*j:
                    a=start+i*width+j
                    q=(a-width-1,a-width,a,a-1)
                    self.faces.append(q[::-1] if flip else q)
                    self.indices.append(idx)
                    self.smooth.append(smooth)
    def patch(self,m,nx,ny,fn,uv=None,**kw):
        def make(f):
            return [[f(i/nx,j/ny) for i in range(nx+1)] for j in range(ny+1)]
        self.rows(m,make(fn),make(uv) if uv else None,**kw)
    def turn(self,m,profile,x=0,y=0,z=0,n=48,T=None,planar=False):
        # Cross sections are listed from underside, up exterior, then down interior.
        grid=[];uv=[]
        for r,h in profile:
            row=[];tex=[]
            for j in range(n+1):
                a=j*TAU/n
                u=max(.00002,r)*cos(a);v=max(.00002,r)*sin(a)
                row.append((x+u,y+v,z+h))
                tex.append((u,v) if planar else ((a*profile[0][0],h) if planar is None else (h,a*r)))
            grid.append(row);uv.append(tex)
        self.rows(m,grid,uv,T)
    def ring(self,m,x,y,z,r,d,n=48,T=None):
        self.turn(m,[(r+d*cos(j*pi/4),d*sin(j*pi/4)) for j in range(9)],x,y,z,n,T)
    def bead(self,m,p,rx,ry=None,rz=None,T=None,n=14):
        ry=ry or rx;rz=rz or rx
        def pt(u,v):
            a=u*TAU;b=(v-.5)*(pi-.0005)
            return (p[0]+rx*cos(a)*cos(b),p[1]+ry*sin(a)*cos(b),p[2]+rz*sin(b))
        self.patch(m,n,n//2,pt,T=T)
    def sweep(self,m,path,r,n=12,T=None,wrap=False,flat=1):
        path=[V(p) for p in path]
        grid=[];uv=[]
        dist=0
        if wrap:path.append(path[0])
        for i,p in enumerate(path):
            j=i+1
            d=(path[j if j<len(path) else (1 if wrap else i)]-path[i-1 if i else (-2 if wrap else 0)]).normalized()
            if i==0:
                b=V((0,0,1)) if abs(d.z)<.91 else V((0,1,0))
            else:
                dist+=(p-path[i-1]).length
            a=b.cross(d).normalized();b=d.cross(a)
            rad=r if isinstance(r,(int,float)) else r[i%len(r)]
            grid.append([p+rad*(cos(TAU*k/n)*a+sin(TAU*k/n)*b*flat) for k in range(n+1)])
            uv.append([(dist,TAU*rad*k/n) for k in range(n+1)])
        self.rows(m,grid,uv,T)
    def rod(self,m,a,b,r,r2=None,n=14,T=None):
        v=V(b)-V(a)
        self.sweep(m,[V(a),V(a)+v*.015,V(a)+v*.985,V(b)],[r*.83,r,r2 or r,(r2 or r)*.84],n,T)
    def slab(self,m,p,w,d,h,r=.004,T=None,n=3,grain=0):
        # A radiused edge is swept around a rounded rectangle, with separate flat caps.
        r=min(w*.48,d*.48,h*.48,r)
        corners=max(r,min(min(w,d)*.1,r*2.4))
        grid=[];uv=[]
        for sign in [-1,1]:
            for j in range(n+1):
                a=(j/n-1+int(sign>0))*pi/2
                dz=sign*(h/2-r)+r*sin(a)
                radius=corners-r*(1-cos(a))
                row=[];tex=[]
                for k in range(4):
                    for q in range(n+1):
                        t=(k+q/n)*pi/2
                        x=(1 if k in (0,3) else -1)*(w/2-corners)+radius*cos(t)
                        y=(1 if k in (0,1) else -1)*(d/2-corners)+radius*sin(t)
                        row.append((p[0]+x,p[1]+y,p[2]+dz))
                        tex.append([(x,y+dz),(y,x+dz),(dz,x+y)][grain])
                grid.append(row+[row[0]]);uv.append(tex+[tex[0]])
        self.rows(m,grid,uv,T)
        for i,sg in [(0,-1),(-1,1)]:
            first=len(self.verts)-len(grid)*len(grid[0])+(i%len(grid))*len(grid[0])
            face=tuple(range(first,first+len(grid[0])-1))
            self.faces.append(face[::sg]);self.indices.append(self.mats.index(m));self.smooth.append(False)
    def mesh(self):
        me=bpy.data.meshes.new('3B / '+self.name)
        me.from_pydata(self.verts,[],self.faces)
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.indices)
        me.polygons.foreach_set('use_smooth',self.smooth)
        me.update()
        layer=me.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',[v for face in self.faces for i in face for v in self.uv[i]])
        return me
    def finish(self,category,T=I):
        return place(self.name,self.mesh(),T,category)
