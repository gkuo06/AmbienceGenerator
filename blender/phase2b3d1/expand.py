"""Blender, read-only. The same parameters as phase2b3d/derive.py. Never save the master."""
import sys
import json
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/'phase2b3d'), str(HERE)]
import derive as d
import bpy
from mathutils import Matrix
import numpy as np
from encode import geometry, PRINT_TILE, JADE, digest, unpack, SOURCE
from surfaces import swatch
from irradiance import bake, pack

# Reproduce v2 chart geometry without rasterizing the common surfaces a second time.
class Layout:
    def upholstery(self, i, *unused):
        return [(8,648,496,368),(520,648,496,368),(8,8,1008,624)][i]

    def binding(self,*unused):
        pass


def base(scene):
    oat,contents,case = d.select(scene)
    trim,lamp = d.fittings(scene)
    lamp = [o for o in lamp if o.name.split('.')[0] not in ('Lamp ledge','Fine edge')]
    placement = d.inset_lamp(contents,case,lamp)
    assert len(lamp)==37
    chairs = list(d.chair(oat,Layout()))
    volumes = list(d.library(contents,case+trim,Layout()))
    shade = list(d.lamp_parts(lamp))
    pack(chairs+volumes+shade)
    return oat,contents,case,trim,lamp,placement,chairs,volumes,shade


def decor(o):
    m = o.matrix_world
    if 'Wheel thrown' in o.data.name:
        # Use the 3B vessel's actual wheel profile, downsample around its circumference.
        u = np.linspace(0,2*np.pi,25)
        profile = [(0,0),(.49,0),(.51,.06),(.66,.10),(.91,.232),(.98,.326),(1,.424),(.95,.54),
                   (.844,.61),(.53,.71),(.4,.785),(.37,.92),(.41,.965),(.43,.996),(.334,1),(.31,.97),(.31,.88),(.22,.77),(0,.68)]
        for points,tile in [(np.array(profile)*[.107,.329],JADE),
                            ([(.04173+.0024*np.cos(a),.306957+.0024*np.sin(a)) for a in np.linspace(0,2*np.pi,7)],swatch('brass'))]:
            grid = [[(r*np.cos(t),r*np.sin(t),z) for t in u] for r,z in points]
            yield d.Chart('Rayon',d.transform(grid,m),tile,density=.72)
    else:
        assert 'Cabinet print 0' in o.data.name,o.name
        yield from d.panel((0,0,.154),(.392,.039,.308),m,swatch('wood'),.6,.002)
        for sign in (-1,1):
            for center,size,key in [((0,-.025,.154+sign*.141),(.384,.017,.016),'brass'),
                                    ((sign*.183,-.025,.154),(.018,.017,.266),'brass'),
                                    ((sign*.14,.045,.009),(.037,.104,.018),'wood')]:
                yield from d.panel(center,size,m,swatch(key),.4)
        yield from d.panel((0,-.021,.154),(.35,.004,.266),m,swatch('pages'),.67)
        p = [[(x,-.024,z) for x in (-.1555,.1555)] for z in (.269,.04)]
        yield d.Chart('Rayon',d.transform(p,m),PRINT_TILE,flip=True,density=1.35)


def extra(scene,first):
    oat,contents,case,trim,lamp,placement,chairs,volumes,shade = first
    visible = [o for o in scene.objects if o.type=='MESH' and not o.hide_render]
    fen, = [o for o in visible if 'Fauteuil / fen' in o.name]
    M = fen.matrix_world @ oat.matrix_world.inverted()
    diff = np.linalg.norm(d.transform(d.source_mesh(oat),M)-d.source_mesh(fen),axis=1)
    assert diff.max()<.01
    second = [o for o in visible if any(c.name.endswith('Salon / bay 04') for c in o.users_collection)]
    cabinet = [o for o in visible if any(c.name=='Bookshelves' for c in o.users_collection)
               and abs(o.location.x-4.22)<.82 and o.location.z<3.1 and abs(o.location.y-5.72)<.24]
    rails = [o for o in visible if abs(o.location.x-4.22)<.79 and abs(o.location.y-5.72)<.27
             and o.location.z<3.1 and o.name.split('.')[0] in {'Fluted stile','Inlay','Cornice','Lipping'}]
    assert (len(cabinet),len(rails))==(10,12)
    titles = {int(o.data.name.split('Binding ')[1][:2]) for o in contents if 'Binding ' in o.data.name}
    assert not titles.intersection({18,19})
    groups = {}
    substitutes = {}
    for o in second:
        if 'Binding ' in o.data.name:
            index = int(o.data.name.split('Binding ')[1][:2])
            # Match the binding family first. Keep the actual pose of every book.
            tile = min(titles,key=lambda i:((index-i)%3!=0,abs(i-index),i))
            if tile!=index:
                substitutes[o.name]=[index,tile]
            groups[o.name] = list(d.volume(o,tile))
        else:
            groups[o.name] = list(decor(o))
    # Butt the two long cabinet caps at a single end grain. A projecting cap on
    # either side of the seam would otherwise repeat coplanar lacquered faces.
    for o in cabinet+rails:
        parts = list(d.library([], [o], Layout()))
        points = d.source_mesh(o)
        left = points[:,0].min()
        if left<3.415 and points[:,2].min()>2.7:
            cut = 3.415 if o in cabinet or o.dimensions.x>1.65 else 3.3875
            if left<cut:
                for c in parts:
                    c.p[:,:,0] += np.clip((left+.006-c.p[:,:,0])/.003,0,1)*(cut-left)
        groups[o.name] = parts
    bay = sum(groups.values(),[])
    stats = pack(bay)
    return fen,M,second,cabinet,rails,groups,dict(books=len(second)-2,substitutions=substitutes,charts=stats,
        chairSourceErrorMm=float(diff.max()*1000),sourceObjects=[fen.name,*groups],blenderTransform=[list(row) for row in M])


def main():
    out = d.args.out.resolve()
    if out.exists() or not 8<=d.args.rays<=512:
        raise ValueError('Use a fresh output folder and 8 to 512 rays')
    scene = d.open_source()
    first = base(scene)
    oat,contents,case,trim,lamp,placement,chairs,volumes,shade = first
    fen,M,second,cabinet,rails,groups,record = extra(scene,first)
    # Cross-check the existing UV1 layout against the byte-pinned baseline.
    blob = (SOURCE/'salon.glb').read_bytes()
    assert geometry(d.export(chairs+volumes+shade,[])[0])==geometry(blob)
    bay = sum(groups.values(),[])
    for c in chairs:
        c.p = d.transform(c.p,M)
        c.n = c.n @ np.asarray(M)[:3,:3].T
    candidate,stats = d.export(chairs+bay,[])
    C = Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
    transform = C @ M @ C.inverted()
    objects = [fen,*second,*cabinet,*rails,oat,*contents,*case,*trim,*lamp]
    deps = bpy.context.evaluated_depsgraph_get()
    obs = [o.evaluated_get(deps) if o.modifiers else o for o in objects]
    for o in obs:
        o.data.calc_loop_triangles()
    record.update(source=d.DIGEST,rays=d.args.rays,chairMatrix=[list(row) for row in transform],
                  sourceTriangles=[len(fen.data.loop_triangles),sum(len(o.data.loop_triangles) for o in obs[1:1+len(groups)])],
                  meshes=stats)
    print('Expanded',record['books'],stats,record['chairSourceErrorMm'],flush=True)
    placement['expanded'] = True
    light,contact = bake(chairs,obs,d.args.rays,placement,receiver=-1.73)
    east,_ = bake(bay,obs,d.args.rays,placement,receiver=None)
    assert digest(d.ROOT/'blender/authored/phase2b3c/Winter-Cafe-2B3C.blend')==d.DIGEST
    out.mkdir(parents=True,exist_ok=False)
    record['files'] = {}
    for name,data in [('east.glb',geometry(candidate,True)),('fen.png',light),('fen-contact.png',contact),('east.png',east)]:
        (out/name).write_bytes(data)
        record['files'][name] = {'sha256':digest(out/name),'bytes':len(data)}
    (out/'placements.json').write_text(json.dumps(record,indent=2,default=float)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
