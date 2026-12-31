"""Derive a two-draw hearth edition directly from the verified 3C scene, in memory."""
import sys
import json
import argparse
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from references import open_source, select, sha, DIGEST, ROOT

parser = argparse.ArgumentParser()
parser.add_argument('--out',required=True,type=Path,help='New empty destination, e.g. public/assets/hearth/phase2b3d/v2')
parser.add_argument('--pillow',type=Path,help='Optional directory containing PIL for Blender Python')
parser.add_argument('--edition',choices=['v1','v2'],default='v2')
parser.add_argument('--rays',type=int,default=64)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
if args.pillow:
    sys.path.append(str(args.pillow))

import numpy as np
from mathutils import Matrix
from surfaces import Atlas, rect, field, unit, spine, board, swatch, globe
from irradiance import bake, pack
from gltf import export


def transform(p,M):
    m = np.asarray(M)
    return np.asarray(p)@m[:3,:3].T + m[:3,3]


def source_mesh(o):
    vertices = np.empty(len(o.data.vertices)*3,dtype=np.float32)
    o.data.vertices.foreach_get('co',vertices)
    return transform(vertices.reshape(-1,3),o.matrix_world)


class Chart:
    def __init__(self,group,points,area,flip=False,uv=None,density=1,normal=None):
        self.group = group
        self.p = np.array(points,dtype=float)
        ny,nx = self.p.shape[:2]
        if uv is None:
            uv = np.linspace(0,1,nx),np.linspace(0,1,ny)
        u,v = np.meshgrid(*uv)
        self.uv = rect(area,u,v)
        self.n = field(self.p,flip)[1] if normal is None else normal
        self.n = unit(self.n)
        # Mean arc lengths give bent book spines and the shell more pixels than minor fittings.
        self.extent = np.array([np.linalg.norm(np.diff(self.p,axis=k),axis=-1).sum(axis=k).mean()
                                for k in [1,0]])*density
        self.flip = flip
        i = np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].reshape(-1,1)
        f = np.concatenate([i+[0,1,nx+1],i+[0,nx+1,nx]]).astype(int)
        if flip:
            f = f[:,::-1]
        a,b,c = self.p.reshape(-1,3)[f].transpose(1,0,2)
        self.f = f[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-11]
        if not len(self.f):
            raise ValueError(group)
        self.light_rect = None

    def light_uv(self,size):
        x,y,w,h = self.light_rect
        u,v = np.meshgrid(np.linspace(x+.5,x+w-.5,self.p.shape[1]),np.linspace(y+.5,y+h-.5,self.p.shape[0]))
        return np.stack([u,v],axis=-1)/size


def chair(o,atlas):
    """Replay only the patch topology to address the actual approved vertex buffer."""
    import workshop as w
    import furniture
    for attr in ['brass','bronze','wal','linen','velvet','pipe']:
        setattr(w,attr,attr)
    grids = []

    class Layout(w.Piece):
        def rows(self,m,grid,uv=None,T=None,smooth=True,flip=False):
            grids.append((m,len(grid),len(grid[0]),flip))

        def finish(self,*_):
            pass

    previous = furniture.Piece
    furniture.Piece = Layout
    try:
        furniture.lounge(1)
    finally:
        furniture.Piece = previous
    points = source_mesh(o)
    offset = number = 0
    for m,ny,nx,flip in grids:
        p = points[offset:offset+nx*ny].reshape(ny,nx,3)
        offset += ny*nx
        if m=='linen' and nx>100:
            sx,sy = [(32,16),(40,24),(80,32)][number]
        elif m=='pipe':
            sx,sy = 5,40 if ny<140 else 56
        elif m=='linen':
            sx,sy = 4,8
        else:
            sx,sy = 10,ny-1
        ix = np.rint(np.linspace(0,nx-1,sx+1)).astype(int)
        iy = np.rint(np.linspace(0,ny-1,sy+1)).astype(int)
        low = p[iy][:,ix]
        uv = (ix/(nx-1),iy/(ny-1))
        if m=='linen' and nx>100:
            # The source shell is double-sided in Cycles. glTF backface culling needs
            # outward winding on the convex back and inward winding on the seat side.
            if number==2:
                flip = False
            tile = atlas.upholstery(number,p,low,*uv,flip)
            number += 1
            yield Chart('Fauteuil',low,tile,flip,uv,density=1.54)
        else:
            tile = swatch({'wal':'wood','brass':'brass','bronze':'bronze'}.get(m,'cord'))
            yield Chart('Fauteuil',low,tile,flip,density=.48,normal=field(p,flip)[1][iy][:,ix])
    assert offset==len(points) and number==3


def quad(group,a,b,c,d,area,density=1,flip=False):
    return Chart(group,[[a,b],[d,c]],area,density=density,flip=flip)


def panel(center,dimensions,M,area,density=1,bevel=0):
    """Inset faces with fitted 45 degree arrises on the cabinet fronts."""
    center = np.asarray(center)
    half = np.asarray(dimensions)*.5
    def face(points,skin,scale):
        pts = transform(np.array(points)+center,M)
        return quad('Rayon',*pts,skin,density=scale)
    for axis in range(3):
        i,j = (axis+1)%3,(axis+2)%3
        if half[i]<half[j]:
            i,j = j,i
        for sign in (-1,1):
            normal = np.eye(3)[axis]*sign
            a = np.eye(3)[i]
            b = np.cross(normal,a)
            p = normal*half[axis]
            u,v = a*(half[i]-bevel),b*(half[j]-bevel)
            def tile(face):
                return area if isinstance(area,tuple) else area(face,sign)
            yield face([p-u-v,p+u-v,p+u+v,p-u+v],tile(axis),density*(1 if axis!=1 or sign<0 else .28))
            if not bevel:
                continue
            # Each of the twelve edges is emitted just once.
            for k in range(axis+1,3):
                for s in (-1,1):
                    across = np.eye(3)[k]*s
                    edge = np.cross(normal,across)
                    h = edge*half[3-axis-k]
                    q = p+across*half[k]
                    a1,a2 = q-across*bevel,q-normal*bevel
                    yield face([a1-h,a2-h,a2+h,a1+h],swatch('wood'),.24)


def volume(o,index):
    M = o.matrix_world
    # Keep the board and fore-edge depth. Five curved strips follow the same spine profile.
    x = np.linspace(-.03,.03,7)
    y = -.0102+.0109*(x/.03)**2
    p = np.array([np.stack([x,y,np.full_like(x,z)],axis=1) for z in (0,.33)])
    yield Chart('Rayon',transform(p,M),spine(index),density=1.16)
    cover = tuple([*spine(index)[:2],2,180])
    # Narrow cloth return on each board, warm paper on the page block.
    for sign in (-1,1):
        a = .030*sign
        yield Chart('Rayon',transform([[(a,.0007,z),(a,.238,z)] for z in [0,.33]],M),
                    cover,flip=sign<0,density=.41)
    for z in [0,.33]:
        yield quad('Rayon',*transform([(-.03,0,z),(.03,0,z),(.03,.238,z),(-.03,.238,z)],M),
                   swatch('pages'),.47,flip=z==0)
    # Close the back and the two curved shoulders for leaning or stacked copies.
    yield Chart('Rayon',transform([[(.03,.238,z),(-.03,.238,z)] for z in (0,.33)],M),swatch('pages'),density=.2)
    for z in [0,.33]:
        shoulder = p[int(z>0)].copy()
        shoulder[:,1] = .000701
        yield Chart('Rayon',transform([p[int(z>0)],shoulder],M),cover,flip=z==0,density=.23)


def ornament(o):
    if 'bookend' in o.data.name.lower():
        yield from panel((0,0,.008),(.098,.18,.016),o.matrix_world,swatch('bronze'),.45)
        for j in range(5):
            h = .2-.03*j
            yield from panel((-.04+.017*j,0,.015+h/2),(.017,.157,h),o.matrix_world,
                             swatch('brass' if j%2 else 'bronze'),.45)
    else:
        assert 'meridian' in o.data.name.lower(),o.data.name
        M = o.matrix_world
        axis = M@Matrix.Translation((0,0,.215))@Matrix.Rotation(-.32,4,'Y')
        def lathe(profile,T,material,n=16):
            u = np.linspace(-np.pi,np.pi,n+1)
            grid = [[(r*np.cos(t),r*np.sin(t),z) for t in u] for r,z in profile]
            return Chart('Rayon',transform(grid,T),material,density=.65)
        yield lathe([(.1,.001),(.1,.018),(.082,.025),(.038,.029),(.016,.043),(.014,.089)],M,swatch('wood'))
        yield lathe([(.128*np.cos(a),.128*np.sin(a)) for a in np.linspace(-1.57,1.57,15)],axis,globe(),28)
        yield lathe([(.0045,-.157),(.0045,.157)],axis,swatch('brass'),8)
        hoop = [(.145+.0054*np.cos(t),.0054*np.sin(t)) for t in np.linspace(0,2*np.pi,7)]
        yield lathe(hoop,M@Matrix.Translation((0,0,.215))@Matrix.Rotation(np.pi/2,4,'X'),swatch('brass'),36)


def fittings(scene):
    trim = []
    lamp = []
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render:
            continue
        x,y,z = o.location
        stem = o.name.split('.')[0]
        if abs(x-2.57)<.79 and abs(y-5.72)<.27 and z<3.1 and stem in {'Fluted stile','Inlay','Cornice','Lipping'}:
            trim.append(o)
        if abs(x-2.39)<.15 and abs(y-5.285)<.20 and z<1.61 and stem in {'Stem','Foot','Silk','Binding','Seam','Lamp ledge','Fine edge'}:
            lamp.append(o)
    print('Joinery and lamp',len(trim),len(lamp),[o.name for o in lamp if not o.name.startswith('Seam')],flush=True)
    return trim,lamp


def inset_lamp(books,case,lamp):
    """Place the reading light on the middle board, only in this in-memory derivative."""
    import bpy
    def box(o):
        points = source_mesh(o)
        return points.min(axis=0),points.max(axis=0)
    def piece(name):
        obj, = [o for o in lamp if o.name.split('.')[0]==name]
        return obj

    # Select the five horizontal boards by thickness, independent of scene enumeration.
    boards = sorted((box(o) for o in case if abs(o.dimensions.z-.045)<.0001),key=lambda b:b[0][2])
    assert len(boards)==5
    front = boards[2][0][1]
    top = boards[2][1][2]
    ceiling = boards[3][0][2]
    row = sorted((o for o in books if abs(box(o)[0][2]-top)<.001),key=lambda o:box(o)[0][0])
    assert len(row)==16
    # Keep the runs together. Use a little of the free space on either side of the gap.
    shifts = [(o,-.023) for o in row[3:7]]+[(row[7],.036)]
    for o,delta in shifts:
        o.location.x += delta
    bpy.context.view_layer.update()
    edges = [box(o) for o in row]
    assert all(a[1][0]<b[0][0] for a,b in zip(edges,edges[1:]))
    left,right = edges[6][1][0],edges[7][0][0]
    x,y = (left+right)/2,front+.086
    scale = .59
    foot = piece('Foot')
    lo,hi = box(foot)
    origin = ((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2])
    move = Matrix.Translation((x,y,top)) @ Matrix.Scale(scale,4) @ Matrix.Translation(tuple(-v for v in origin))
    for o in lamp:
        o.matrix_world = move @ o.matrix_world
    bpy.context.view_layer.update()

    # The old stem passed through the ledge. Shorten it to meet the top of the brass foot.
    base,cap = box(foot)
    stem = piece('Stem')
    low,high = box(stem)
    stem.matrix_world = (Matrix.Translation((0,0,high[2])) @
                         Matrix.Diagonal((1,1,(high[2]-cap[2])/(high[2]-low[2]),1)) @
                         Matrix.Translation((0,0,-high[2])) @ stem.matrix_world)
    bpy.context.view_layer.update()
    lo,hi = np.array([box(o) for o in lamp]).transpose(1,0,2)
    minimum,maximum = lo.min(axis=0),hi.max(axis=0)
    assert abs(base[2]-top)<1e-6 and abs(box(stem)[0][2]-cap[2])<1e-6
    assert minimum[2]>=top-1e-6 and maximum[2]<ceiling
    assert minimum[1]>=front and maximum[1]<boards[2][1][1]
    assert min(minimum[0]-left,right-maximum[0])>.028
    rim = min(box(o)[0][2] for o in lamp if o.name.split('.')[0]=='Binding')
    return dict(scale=scale,shelfTop=top,footBottom=base[2],footSetback=base[1]-front,
                shadeWidth=maximum[0]-minimum[0],height=maximum[2]-top,
                leftClearance=minimum[0]-left,rightClearance=right-maximum[0],
                headroom=ceiling-maximum[2],setback=minimum[1]-front,
                light=[x,y,rim-.012],shiftX={o.name:delta for o,delta in shifts})


def lamp_parts(lamp):
    for o in lamp:
        name = o.name.split('.')[0]
        if name=='Seam':
            continue  # Transferred into the parchment chart.
        p = source_mesh(o)
        mx,mn = p.max(axis=0),p.min(axis=0)
        if name in ('Lamp ledge','Fine edge'):
            yield from panel((mx+mn)/2,mx-mn,Matrix.Identity(4),board(2) if name=='Lamp ledge' else swatch('brass'),.64,.002)
            continue
        x,y,z = (mx+mn)/2
        r = (mx[0]-mn[0])/2
        u = np.linspace(0,2*np.pi,33 if r>.05 else 13)
        grid = [[(x+r*np.cos(a),y+r*np.sin(a),h) for a in u] for h in [mn[2],mx[2]]]
        if name=='Silk':
            yield Chart('Rayon',grid,(1420,973,352,43),density=.7)
        else:
            yield Chart('Rayon',grid,swatch('brass'),density=.6)
        if name in ('Foot','Silk'):
            rim = [[(x+r*q*np.cos(a),y+r*q*np.sin(a),mx[2]) for a in u] for q in (1,.0001)]
            yield Chart('Rayon',rim,swatch('brass' if name=='Foot' else 'cord'),density=.45)


def library(objects,case,atlas):
    known = set()
    for o in objects:
        if 'Binding ' in o.data.name:
            idx = int(o.data.name.split('Binding ')[1][:2])
            if idx not in known:
                color = o.data.materials[0].diffuse_color[:3]
                atlas.binding(idx,color)
                known.add(idx)
            yield from volume(o,idx)
        else:
            yield from ornament(o)
    for i,o in enumerate(case):
        points = source_mesh(o)
        mx,mn = points.max(axis=0),points.min(axis=0)
        dims = mx-mn
        def finish(axis,sign):
            lengths = sorted(np.delete(dims,axis))
            if lengths[0]>.175:
                return (1800,8,238,750)
            return board(i%3)
        skin = swatch('brass') if o.name.startswith('Inlay') else finish
        yield from panel((mx+mn)/2,dims,Matrix.Identity(4),skin,.96,.003 if min(dims)>.01 else 0)


def main():
    start = time.perf_counter()
    out = args.out.resolve()
    if out.exists() or not 8<=args.rays<=512:
        raise ValueError('Choose a fresh output directory and 8..512 rays')
    scene = open_source()
    seat, contents, case = select(scene)
    trim,lamp = fittings(scene)
    assert len(contents)==85 and len(case)==10 and len(trim)==12 and len(lamp)==39
    placement = None
    if args.edition=='v2':
        # The old ledge and its brass edge must be absent from BOTH mesh and bake.
        lamp = [o for o in lamp if o.name.split('.')[0] not in ('Lamp ledge','Fine edge')]
        assert len(lamp)==37
        placement = inset_lamp(contents,case,lamp)
    import bpy
    deps = bpy.context.evaluated_depsgraph_get()
    objects = [seat,*contents,*case,*trim,*lamp]
    evaluated = [o.evaluated_get(deps) if o.modifiers else o for o in objects]
    print('Fetched',seat.name,len(contents),len(case),flush=True)
    for mesh in {o.data for o in evaluated}:
        mesh.calc_loop_triangles()
    def summary(obs):
        return dict(objects=len(obs),uniqueMeshes=len({o.data for o in obs}),
                    triangles=sum(len(o.data.loop_triangles) for o in obs),
                    materials=len({m.name for o in obs for m in o.data.materials if m}))
    books = [o for o in contents if 'Binding ' in o.data.name]
    stats = dict(master=DIGEST,blender=__import__('bpy').app.version_string,source=summary(evaluated),
                 chair=summary([seat]),library=summary(evaluated[1:]),bindings=summary(books),
                 joinery=len(trim),lamp=len(lamp),detail=[o.data.name for o in contents if o not in books],rays=args.rays)
    if placement:
        stats['shelfLamp'] = placement
    atlas = Atlas()
    charts = list(chair(seat,atlas))+list(library(contents,case+trim,atlas))+list(lamp_parts(lamp))
    stats['charts'] = pack(charts)
    print('Baking',stats,flush=True)
    light,contact = bake(charts,evaluated,args.rays,placement)
    maps = atlas.textures()
    glb,stats['meshes'] = export(charts,maps)
    stats['textures'] = dict(zip(['sRGB','normal','roughMetal','parchment'],map(len,maps)))
    stats['materials'] = 1
    stats['inputs'] = {p.relative_to(ROOT).as_posix():sha(p) for p in sorted((ROOT/'blender/source-assets').glob('phase2b3*/*'))
                       if p.name.startswith(('dark_wood_','wool_boucle_','spines.png'))}
    out.mkdir(parents=True,exist_ok=False)
    stats['files'] = {}
    for filename,payload in [('salon.glb',glb),('indirect.png',light),('contact.png',contact)]:
        with (out/filename).open('xb') as f:
            f.write(payload)
        stats['files'][filename] = dict(bytes=len(payload),sha256=sha(out/filename))
    with (out/'inventory.json').open('x') as f:
        # The measured geometry may contain Blender float32 scalars.
        json.dump(stats,f,indent=2,default=float)
        f.write('\n')
    print('Finished',stats['files'],round(time.perf_counter()-start,2),flush=True)


if __name__=='__main__':
    main()
