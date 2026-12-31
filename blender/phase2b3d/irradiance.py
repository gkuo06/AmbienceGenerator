"""Local, diffuse, one-bounce irradiance approximation. No fire, key or moving lights."""
import math
from mathutils.bvhtree import BVHTree
import numpy as np
from PIL import Image, ImageFilter

from surfaces import resample, unit, encode

SIZE = 768
GUTTER = 3


def pack(charts):
    """Stable shelves by height. Each island has its own dilated border and texel centres."""
    for density in range(118,23,-2):
        boxes = [tuple(np.maximum(3,np.ceil(c.extent*density).astype(int))) for c in charts]
        x = y = height = 0
        for i in sorted(range(len(charts)),key=lambda i:-boxes[i][1]):
            w,h = boxes[i]
            if x+w+2*GUTTER>SIZE:
                x = 0
                y += height
                height = 0
            if y+h+2*GUTTER>SIZE or w+2*GUTTER>SIZE:
                break
            charts[i].light_rect = int(x+GUTTER),int(y+GUTTER),int(w),int(h)
            x += w+2*GUTTER
            height = max(height,h+2*GUTTER)
        else:
            return dict(size=SIZE,density=density,gutter=GUTTER,islands=len(charts),
                        shadedPixels=int(sum(w*h for w,h in boxes)))
    raise ValueError('Insufficient space for isolated lighting charts')


def scene_tree(objects,expanded=False):
    # Trace the high resolution approved edition, including every binding and raised cord.
    verts,faces,colors = [],[],[]
    for o in objects:
        m = o.data
        off = len(verts)
        verts.extend(o.matrix_world@v.co for v in m.vertices)
        faces.extend(tuple(i+off for i in f.vertices) for f in m.polygons)
        if 'Fauteuil' in o.name:
            albedo = [.39,.275,.18]
        elif 'Binding' in m.name:
            albedo = np.array(m.materials[0].diffuse_color[:3])*.85
        else:
            albedo = [.136,.057,.028]
        colors.extend([albedo]*len(m.polygons))
    # Finite bounce cards for rug/parquet, solid chimney and rear plaster, no emissive surfaces.
    def card(a,b,c,d,rho):
        faces.append(tuple(range(len(verts),len(verts)+4)))
        verts.extend((a,b,c,d))
        colors.append(rho)
    if expanded:
        card((-5,1,.027),(-1,1,.027),(-1,6,.027),(-5,6,.027),[.245,.119,.065])
        card((-5,5.96,0),(-1,5.96,0),(-1,5.96,3),(-5,5.96,3),[.36,.24,.15])
        card((-1.51,5.32,0),(-1,5.32,0),(-1,5.32,2.95),(-1.51,5.32,2.95),[.52,.38,.22])
    card((-1,1,.027),(5,1,.027),(5,6,.027),(-1,6,.027),[.245,.119,.065])
    card((-1,5.96,0),(5,5.96,0),(5,5.96,3),(-1,5.96,3),[.36,.24,.15])
    card((-1,5.32,0),(1.51,5.32,0),(1.51,5.32,2.95),(-1,5.32,2.95),[.52,.38,.22])
    return BVHTree.FromPolygons(verts,faces),np.asarray(colors+[[0,0,0]])


def illuminate(tree,rho,pos,n,samples,contact=False,placement=None):
    """Cosine-weighted Hammersley disk with a per-texel rotation. RGB is linear irradiance.
    Approximate radiance leaving the first hit by its diffuse albedo times a low-order
    warm room field. Alpha is short-range visibility for the renderer's diffuse IBL.
    """
    rng = np.random.default_rng(290)
    result = []
    cast = tree.ray_cast
    k = np.arange(samples)
    r = np.sqrt((k+.5)/samples)
    phi = np.array([int(format(i,'016b')[::-1],2)/65536*2*math.pi for i in range(samples)])
    for off in range(0,len(pos),2048):
        N = n[off:off+2048]
        P = pos[off:off+2048]+N*(.001 if contact else .003)
        tangent = unit(np.cross(N,np.where(abs(N[:,2:3])>.92,[0,1,0],[0,0,1])))
        angle = rng.uniform(0,2*math.pi,(len(P),1))+phi
        dirs = ((r*np.cos(angle))[...,None]*tangent[:,None,:] +
                (r*np.sin(angle))[...,None]*np.cross(N,tangent)[:,None,:] +
                np.sqrt(1-r*r)[None,:,None]*N[:,None,:])
        hits = []
        limit = 1.16 if contact else 2.6
        for origin,group in zip(P.tolist(),dirs.tolist()):
            for direction in group:
                _,normal,index,d = cast(origin,direction,limit)
                hits.append((index,d,abs(normal.z)) if normal is not None else (-1,99.,0.))
        idx,dist,nz = np.asarray(hits).T.reshape(3,len(P),samples)
        if contact:
            # Weighted horizon visibility on the actual rug plane with tight ferrule contact.
            shadow = .78*np.exp(-dist/.4)+.22*np.exp(-dist/.045)
            result.append(shadow.mean(axis=1))
            continue
        # The open hemisphere replaces Three's ambient term. Only static local hits contribute bounce.
        z = dirs[:,:,2:3]*.5+.5
        sky = np.array([.21,.125,.084])+z*np.array([1.31,1.035,.80])
        wall = rho[idx.astype(int)]*(.55+.54*nz[...,None])*[1.42,1.06,.72]
        near = np.maximum(0,1-dist/2.6)[...,None]
        rgb = (sky+(wall-sky)*near).mean(axis=1)
        # Static shelf fixtures only. Bounded lamp bounce and concealed strips are absent
        # from the live rig. Reject blocked samples against the high resolution collection.
        ids = np.where((P[:,1]>5.30)&(P[:,2]<2.94))[0]
        if len(ids):
            Q = P[ids]
            row = np.clip(np.floor((Q[:,2]-.20)/.516),0,4)
            strip = np.stack([np.clip(Q[:,0],1.92,4.87 if placement and placement.get('expanded') else 3.22),np.full(len(Q),5.385),.59+.516*row],axis=-1)
            if placement:
                # Sample just inside the lower rim, around the stem instead of inside solid brass.
                center = np.array(placement['light'])
                lights = [center+offset for offset in ((.03,0,0),(-.03,0,0),(0,.03,0),(0,-.03,0))]
            else:
                lights = [np.array([2.39,5.285,1.37])]
            for L in [*lights,strip]:
                toward = L-Q
                length = np.linalg.norm(toward,axis=1)
                direction = unit(toward)
                dot = np.maximum(0,np.sum(N[ids]*direction,axis=1))
                if L is strip:
                    intensity = .062/(length**2+.058)
                    intensity *= (row%2==0)*np.clip(toward[:,2]*8,0,1)
                else:
                    area = placement['scale']**2 if placement else 1
                    intensity = (.106*area/len(lights))/(length**2+.058*area)
                strength = dot*intensity
                for i in np.where(strength>.01)[0]:
                    if cast(Q[i].tolist(),direction[i].tolist(),max(.0001,length[i]-.015))[2] is not None:
                        strength[i] = 0
                rgb[ids] += strength[:,None]*[1,.51,.19]
        ao = 1-np.exp(-dist/.50).mean(axis=1)
        result.append(np.column_stack([rgb/2,ao]))
    return np.concatenate(result)


def bake(charts,objects,samples,placement=None,*,receiver=1.73):
    tree,rho = scene_tree(objects,bool(placement and placement.get('expanded')))
    positions,normals = [],[]
    for c in charts:
        x,y,w,h = c.light_rect
        u,v = np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h))
        positions.append(resample(c.p,u,v).reshape(-1,3))
        normals.append(unit(resample(c.n,u,v)).reshape(-1,3))
    texels = illuminate(tree,rho,np.concatenate(positions),np.concatenate(normals),samples,placement=placement)
    canvas = np.zeros((SIZE,SIZE,4),np.uint8)
    i = 0
    g = GUTTER
    for c in charts:
        x,y,w,h = c.light_rect
        patch = texels[i:i+w*h].reshape(h,w,4)
        i += w*h
        # Filter RGB and visibility independently to prevent premultiplied-alpha bleed.
        data = np.clip(np.round(patch*255),0,255).astype(np.uint8)
        for k in range(4):
            data[:,:,k] = Image.fromarray(data[:,:,k]).filter(ImageFilter.GaussianBlur(.78))
        canvas[y-g:y+h+g,x-g:x+w+g] = np.pad(data,((g,g),(g,g),(0,0)),mode='edge')
    print('Irradiance texels',i,flush=True)
    if receiver is None:
        return encode(canvas,'PNG',compress_level=9),None
    # PlaneGeometry + flipY=false maps v=0 to the south edge.
    x,y = np.meshgrid(np.linspace(-.85,.85,192),np.linspace(-.85,.85,192))
    pos = np.stack([receiver+x,3.45+y,np.full_like(x,.029)],axis=-1).reshape(-1,3)
    occ = illuminate(tree,rho,pos,np.broadcast_to([0.,0.,1.],pos.shape),samples,True).reshape(x.shape)
    fade = np.clip((.85-np.maximum(abs(x),abs(y)))/.16,0,1)
    shadow = Image.fromarray((np.clip(occ*1.3*fade,0,.93)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.15))
    return encode(canvas,'PNG',compress_level=9),encode(np.asarray(shadow),'PNG')
