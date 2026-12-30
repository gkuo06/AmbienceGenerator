"""Metre-scale original fireplace construction in the café's approved coordinates."""
import bpy
import math
import random
from mathutils import Vector
from common import xyz, place

class Hearth:
    def __init__(self, collection, materials):
        self.col=collection; self.m=materials; self.rng=random.Random(22123)
        self.objects=[]

    def surface(self,obj,mat,tint=(1,1,1),uv=True):
        obj.data.materials.append(self.m[mat])
        obj['hearth_part']=mat
        place(obj,self.col)
        self.objects.append(obj)
        if len(self.objects)%50==0: print('Authored mesh',len(self.objects),obj.name,flush=True)
        if uv: self.planar_uv(obj,self.m[mat]['tile_metres'])
        colors=obj.data.color_attributes.new(name='SurfaceTint',type='FLOAT_COLOR',domain='CORNER')
        for p in obj.data.polygons:
            for li in p.loop_indices:
                colors.data[li].color=(*tint,1)
        obj.data.color_attributes.active_color=colors
        return obj

    def planar_uv(self,obj,tile):
        uv=obj.data.uv_layers.new(name='UVMap') if not obj.data.uv_layers else obj.data.uv_layers.active
        offset=(self.rng.uniform(0,.9),self.rng.uniform(0,.9))
        for face in obj.data.polygons:
            n=face.normal; axis=max(range(3),key=lambda i:abs(n[i]))
            axes=(1,2) if axis==0 else (0,2) if axis==1 else (0,1)
            for li in face.loop_indices:
                co=obj.data.vertices[obj.data.loops[li].vertex_index].co
                uv.data[li].uv=(co[axes[0]]/tile+offset[0],co[axes[1]]/tile+offset[1])

    def bevel(self,obj,width,segments=3):
        bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new('Hand-softened arris','BEVEL');mod.width=width;mod.segments=segments
        mod.limit_method='ANGLE'
        bpy.ops.object.modifier_apply(modifier=mod.name)
        for poly in obj.data.polygons: poly.use_smooth=True
        mod=obj.modifiers.new('Weighted stone normals','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=50
        bpy.ops.object.modifier_apply(modifier=mod.name)

    def box(self,name,pos,size,mat='Limestone',bevel=.008,tint=None,rotation=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=xyz(pos))
        obj=bpy.context.object;obj.name=name
        w,h,d=size;obj.scale=(w,d,h)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        if mat in ('Limestone','Firebrick'):
            # Millimetric edge variation, not a perfectly machined repeated primitive.
            amount=.0005 if mat=='Limestone' else .0015
            for v in obj.data.vertices:
                v.co += Vector(tuple(self.rng.uniform(-amount,amount) for _ in range(3)))
        if bevel:self.bevel(obj,bevel,4 if mat=='Limestone' else 2)
        obj.rotation_euler.z=rotation
        if tint is None:
            factor=self.rng.uniform(.89,1.035) if mat=='Limestone' else self.rng.uniform(.82,1.02)
            tint=(factor,factor,factor)
        return self.surface(obj,mat,tint)

    def rod(self,name,a,b,radius,mat='Iron',vertices=12):
        av,bv=xyz(a),xyz(b);delta=bv-av
        bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=delta.length,location=(av+bv)/2)
        obj=bpy.context.object;obj.name=name
        obj.rotation_mode='QUATERNION';obj.rotation_quaternion=delta.to_track_quat('Z','Y')
        self.bevel(obj,min(radius*.22,.003),2)
        return self.surface(obj,mat)

    def sphere(self,name,pos,radius,mat='Brass',scale=(1,1,1),tint=(1,1,1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=radius,location=xyz(pos))
        obj=bpy.context.object;obj.name=name;obj.scale=scale
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        for p in obj.data.polygons:p.use_smooth=True
        return self.surface(obj,mat,tint)

    def rock(self,name,pos,radius,mat,scale=(1,1,1),subdivisions=1,tint=(1,1,1)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions,radius=radius,location=xyz(pos))
        obj=bpy.context.object;obj.name=name
        for vertex in obj.data.vertices:
            vertex.co *= self.rng.uniform(.72,1.22)
            vertex.co.x*=scale[0];vertex.co.y*=scale[1];vertex.co.z*=scale[2]
        return self.surface(obj,mat,tint)

    def moulding(self,name,width,profile,mat='Limestone'):
        # An extruded ogee section, defined as (height Y, depth Z) in source metres.
        verts=[tuple(xyz((x,y,z))) for x in (-width/2,width/2) for y,z in profile]
        count=len(profile)
        faces=[tuple(range(count-1,-1,-1)),tuple(range(count,count*2))]
        faces += [(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
        obj=bpy.data.objects.new(name,mesh);self.col.objects.link(obj)
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        self.bevel(obj,.0025,3)
        return self.surface(obj,mat)

    def stonework(self):
        self.box('Hearth | lower plinth', (0,.06,-5.49),(3.15,.12,.96),bevel=.012)
        for i,x in enumerate((-1.05,0,1.05)):
            self.box(f'Hearth | honed slab {i+1}',(x,.165,-5.49),(1.047,.09,.96),bevel=.006)
        for side,x in enumerate((-1.18,1.18)):
            self.box(f'Jamb {side} | foot',(x,.30,-5.61),(.50,.23,.64),bevel=.009)
            for course,(y,h) in enumerate(((.604,.382),(1.009,.423),(1.434,.423))):
                self.box(f'Jamb {side} | limestone block {course+1}',(x,y,-5.62),(.4,h,.57),bevel=.005)
            self.box(f'Jamb {side} | capital',(x,1.68,-5.61),(.48,.18,.64),bevel=.009)
            self.box(f'Jamb {side} | collar',(x,1.585,-5.60),(.435,.038,.595),bevel=.003)
        self.box('Mantel | load-bearing lintel',(0,1.81,-5.62),(2.76,.28,.65),bevel=.013)
        self.moulding('Mantel | understated ogee',2.91,[(1.95,-5.96),(1.95,-5.30),
             (1.962,-5.30),(1.968,-5.275),(1.980,-5.25),(1.997,-5.235),(2.01,-5.23),(2.01,-5.96)])
        self.box('Mantel | rounded shelf',(0,2.0225,-5.60),(2.99,.035,.79),bevel=.007)
        self.box('Trumeau | limestone face',(0,2.50,-5.81),(2.17,1.0,.30),bevel=.009)
        self.moulding('Trumeau | upper cornice',2.53,[(2.87,-6.02),(2.87,-5.34),(2.90,-5.33),
             (2.925,-5.28),(2.94,-5.20),(2.98,-5.20),(3.01,-5.23),(3.01,-6.02)])
        # The original sign remains visible at exactly (0, 2.48, -5.64).

    def bricks(self):
        self.box('Firebox | solid back mortar',(0,.94,-5.968),(1.96,1.46,.06),'Mortar',.002)
        for side in (-1,1):
            self.box(f'Firebox | side mortar {side}',(side*.993,.94,-5.62),(.08,1.46,.65),'Mortar',.002)
        self.box('Firebox | throat',(0,1.675,-5.63),(1.97,.07,.66),'Charcoal',.003)
        # Staggered individual refractory bricks with 5 mm mortar joints.
        for row in range(12):
            y=.2725+row*.12
            start=-.98-(.12 if row%2 else 0)
            for col in range(10):
                left=max(-.98,start+col*.245);right=min(.98,start+col*.245+.240)
                if right-left<.025:continue
                plume=math.exp(-(((left+right)/2)/.65)**2)
                soot=max(.08, .73-.55*(y/1.68)**1.3-.16*plume-self.rng.uniform(0,.14))
                self.box(f'Firebrick | back {row:02d}-{col:02d}',((left+right)/2,y,-5.91),
                         (right-left,.114,.07),'Firebrick',.0035,(soot,soot*.94,soot*.86))
            for side in (-1,1):
                for col in range(4):
                    front=-5.30-col*.245-(.12 if row%2 else 0)
                    back=max(-5.90,front-.24);front=min(-5.30,front)
                    if front-back<.025:continue
                    soot=max(.18,.98-.50*(y/1.68)**1.5-self.rng.uniform(0,.12))
                    # Cooler front cheeks keep readable brick detail in shadow.
                    self.box(f'Firebrick | cheek {side}-{row:02d}-{col:02d}',(side*.95,y,(front+back)/2),
                             (.065,.114,front-back),'Firebrick',.0035,(soot,soot*.95,soot*.89))
        for row in range(3):
            for col in range(8):
                self.box(f'Firebrick | floor {row}-{col}',(-.85+col*.242,.224,-5.39-row*.20),
                         (.236,.028,.194),'Firebrick',.003,(.43,.39,.33))

    def grate(self):
        for x in (-.82,.82):
            side='Left' if x<0 else 'Right'
            self.box(f'Andiron | {side} foot',(x,.246,-5.32),(.052,.30,.42),'Iron',.008)
            self.rod(f'Andiron | {side} spindle',(x,.29,-5.18),(x,.405,-5.18),.017,'Iron',16)
            self.rod(f'Andiron | {side} brass collar',(x,.385,-5.18),(x,.411,-5.18),.028,'Brass',20)
            self.sphere(f'Landmark_{side}BrassFinial',(x,.43,-5.18),.04,'Brass')
            self.rod(f'Andiron | {side} rear leg',(x,.23,-5.70),(x,.36,-5.70),.016)
        self.box('Grate | curved front bearer',(0,.292,-5.205),(1.64,.047,.036),'Iron',.006)
        self.box('Grate | rear bearer',(0,.29,-5.68),(1.62,.038,.035),'Iron',.006)
        for i in range(10):
            x=-.72+i*.16
            self.rod(f'Grate | forged bar {i}',(x,.285,-5.68),(x,.307,-5.23),.012,'Iron',10)
        for x in (-.81,.81):
            for z in (-5.22,-5.64):self.sphere('Grate | hand-peened rivet',(x,.32,z),.013,'Iron',(.9,.8,.55))

    def log(self,index,a,b,radius,arc=math.pi*1.2,roll=0):
        rng=random.Random(22100+index)
        length=(xyz(b)-xyz(a)).length
        rings=25; radial=25
        start=-arc/2
        # Irregular split sector, with a pith edge and bark along the outer arc.
        cross=[(0,-radius*.28)]
        for j in range(radial):
            ang=start+j*arc/(radial-1)
            cross.append((radius*math.cos(ang),radius*math.sin(ang)))
        n=len(cross); verts=[]
        radial_jitter=[rng.uniform(.88,1.13) for _ in cross]
        for i in range(rings):
            t=i/(rings-1)
            for j,(cy,cz) in enumerate(cross):
                ripple=radial_jitter[j]*(1+.035*math.sin(i*1.7+j*4.3)+.04*math.sin(i*.46+index))
                endjag=(rng.uniform(-.008,.008) if i in (0,rings-1) else 0)
                verts.append(((t-.5)*length+endjag,cy*ripple+.009*math.sin(t*5+index),cz*ripple+.006*math.sin(t*8)))
        faces=[]; roles=[]
        for i in range(rings-1):
            for j in range(n):
                faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
                roles.append(0 if j in (0,n-1) else 1)
        faces += [tuple(range(n-1,-1,-1)),tuple((rings-1)*n+j for j in range(n))];roles += [2,2]
        mesh=bpy.data.meshes.new(f'Split oak {index}');mesh.from_pydata(verts,[],faces);mesh.update()
        obj=bpy.data.objects.new(f'Firewood | split oak {index}',mesh);self.col.objects.link(obj)
        obj.location=(xyz(a)+xyz(b))/2
        obj.rotation_mode='QUATERNION'
        from mathutils import Quaternion
        obj.rotation_quaternion=(xyz(b)-xyz(a)).to_track_quat('X','Z') @ Quaternion(Vector((1,0,0)),roll)
        for name in ('SplitOak','Bark','EndGrain','Charcoal'):mesh.materials.append(self.m[name])
        uv=mesh.uv_layers.new(name='UVMap')
        colors=mesh.color_attributes.new(name='SurfaceTint',type='FLOAT_COLOR',domain='CORNER')
        mesh.color_attributes.active_color=colors
        for poly,role in zip(mesh.polygons,roles):
            poly.material_index=role
            # Char is concentrated on the side nearest the ember bed, in nonuniform patches.
            if role==1 and poly.center.z < -.024+.009*math.sin(poly.center.x*21+index):poly.material_index=3
            poly.use_smooth=role==1
            for li in poly.loop_indices:
                co=mesh.vertices[mesh.loops[li].vertex_index].co
                if role==2:tex=(.5+co.y/(radius*2.5),.5+co.z/(radius*2.5))
                else:tex=((co.x+length/2)/.65,((math.atan2(co.z,co.y)+math.pi)/(2*math.pi))*.6)
                uv.data[li].uv=tex
                char_edge=.25 if co.z<-.035 else .60+index*.025
                colors.data[li].color=(char_edge,char_edge*.97,char_edge*.90,1)
        obj['hearth_part']='Firewood';self.objects.append(obj)
        # Dark open end checks, not just painted grain. Small wedges split the exposed ends.
        for end in (-1,1):
            for crack in range(3):
                angle=start+.25+crack*arc/3+rng.uniform(-.2,.2)
                rr=radius*rng.uniform(.42,.85)
                center=Vector((end*(length/2+.004),radius*.08,-radius*.05))
                outer=center+Vector((0,math.cos(angle)*rr,math.sin(angle)*rr))
                p1=obj.matrix_world @ center; p2=obj.matrix_world @ outer
                # Update local/world transform before converting this detail to source coordinates.
                bpy.context.view_layer.update()
                p1=obj.matrix_world @ center;p2=obj.matrix_world @ outer
                def source(p):return (p.x,p.z,-p.y)
                self.rod(f'Firewood | end check {index}-{end}-{crack}',source(p1),source(p2),.0015,'Charcoal',5)
        return obj

    def fuel(self):
        self.log(1,(-.69,.37,-5.32),(.29,.35,-5.65),.103,math.pi*1.18,.5)
        self.log(2,(-.36,.35,-5.70),(.67,.37,-5.36),.105,math.pi*.98,2.0)
        self.log(3,(-.55,.52,-5.55),(.48,.49,-5.40),.093,math.pi*1.22,-.45)
        self.log(4,(-.43,.40,-5.78),(.31,.44,-5.58),.082,math.pi*1.1,1.8)
        self.log(5,(.16,.54,-5.67),(.62,.49,-5.48),.073,math.pi*.95,-1.3)
        # A shallow irregular ash mound and individual embers / charcoal retain actual depth.
        rings=6; segments=60;verts=[tuple(xyz((0,.246,-5.50)))];faces=[]
        for ring in range(1,rings+1):
            rr=ring/rings
            for i in range(segments):
                angle=i*math.tau/segments
                edge=1+.05*math.sin(i*3.1)+.04*math.sin(i*.7)
                x=.81*rr*math.cos(angle)*edge;z=-5.50+.29*rr*math.sin(angle)*edge
                y=.233+.018*(1-rr*rr)+self.rng.uniform(-.004,.004)
                verts.append(tuple(xyz((x,y,z))))
        for i in range(segments):faces.append((0,1+i,1+(i+1)%segments))
        for ring in range(rings-1):
            for i in range(segments):
                a=1+ring*segments+i;b=1+ring*segments+(i+1)%segments
                faces.append((a,b,b+segments,a+segments))
        mesh=bpy.data.meshes.new('Ash mound');mesh.from_pydata(verts,[],faces);mesh.update()
        obj=bpy.data.objects.new('Fuel bed | shallow ash',mesh);self.col.objects.link(obj);self.surface(obj,'Ash')
        for i in range(105):
            x=self.rng.uniform(-.73,.73);z=self.rng.uniform(-5.76,-5.27)
            mat='Ember' if i%3==0 else 'Charcoal'
            self.rock(f'Fuel bed | {mat} {i}',(x,.255+self.rng.uniform(0,.025),z),self.rng.uniform(.009,.037),
                      mat,(self.rng.uniform(.8,1.8),self.rng.uniform(.8,1.3),self.rng.uniform(.35,.75)),2 if i%5==0 else 1)
        for i in range(35):
            self.rock(f'Fuel bed | pale ash flake {i}',(self.rng.uniform(-.81,.81),.248,self.rng.uniform(-5.78,-5.25)),
                      self.rng.uniform(.006,.016),'Ash',(1.6,1,.15),1,(1.1,1.1,1.1))

    def build(self):
        self.stonework();self.bricks();self.grate();self.fuel()
        return self.objects
