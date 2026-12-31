"""Replay all labelled GLB chart spans, then validate world-space placements in Blender.
Usage with Blender -b -P physical.py -- --out NEW_FOLDER --pillow PIL_DIR
"""
import sys
import json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import expand as e
from placement import Solid, contact, pairs, inspect_pair, upper
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
import numpy as np
from PIL import Image

ROOT=e.d.ROOT
PUBLIC=ROOT/'public/assets/hearth/phase2b3d1/v1'
EXT=PUBLIC/'extension'
ART=ROOT/'artifacts/phase2b3d1'


def shape(name,charts):
    vertices,faces=[],[]
    for c in charts:
        faces.extend((c.f+len(vertices)).tolist())
        vertices.extend(c.p.reshape(-1,3).tolist())
    return Solid(name,vertices,faces)


def intersections(a,b):
    def tree(obj):
        return BVHTree.FromPolygons(obj.vertices,obj.faces,all_triangles=True,epsilon=0.0)
    return len(tree(a).overlap(tree(b)))


def first_groups(parts,contents,case,trim,lamp):
    groups={}
    for o in contents:
        if 'Binding ' in o.data.name:
            cs=list(e.d.volume(o,int(o.data.name.split('Binding ')[1][:2])))
        else:
            cs=list(e.d.ornament(o))
        groups[o.name]=cs
    used=sum(map(len,groups.values()))
    for o in case+trim:
        count=len(list(e.d.library([],[o],e.Layout())))
        groups[o.name]=parts[used:used+count]
        used+=count
    assert used==len(parts)
    for o in lamp:
        cs=list(e.d.lamp_parts([o]))
        if cs:
            groups[o.name]=cs
    # Enforce the very same position spans as those sent to the GLB writer.
    for c,p in zip(sum(groups.values(),[]),parts+list(e.d.lamp_parts(lamp)),strict=True):
        assert np.array_equal(c.p,p.p)
    return groups


def validate():
    out=e.d.args.out
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):
        raise FileExistsError('Use an empty evidence directory')
    scene=e.d.open_source()
    first=e.base(scene)
    oat,books,case,trim,lamp,placement,chairs,volumes,shade=first
    fen,M,second,cabinet,rails,extra,metadata=e.extra(scene,first)
    # Bytes prove the geometry-aware tests refer to the exact exported buffers.
    assert e.geometry(e.d.export(chairs+volumes+shade,[])[0])==(PUBLIC/'pair.glb').read_bytes()
    assert e.geometry(e.d.export(chairs+sum(extra.values(),[]),[])[0],True)==(EXT/'east.glb').read_bytes()
    groups=first_groups(volumes,books,case,trim,lamp)
    result=[]
    reviews=[]
    book_count=0
    for items,boards,dictionary in [(books,case,groups),(second,cabinet,extra)]:
        meshes={k:shape(k,v) for k,v in dictionary.items()}
        supports=[meshes[o.name] for o in boards if abs(o.dimensions.z-.045)<.0001]
        assert len(supports)==5
        solids=[meshes[o.name] for o in items]
        flat=[s for s in solids if s.name.startswith('Flat')]
        for obj in solids:
            z=obj.bounds()[2][0]
            row=max((b for b in supports if b.bounds()[2][1]<=z+.03),key=lambda b:b.bounds()[2][1])
            choices=[row]+[p for p in flat if p.bounds()[2][1]<=z+.005]
            result.append(contact(obj,choices,tolerance=.002))
        book_count+=len([o for o in items if 'Binding ' in o.data.name])
        if items is books:
            foot,=[s for k,s in meshes.items() if k.startswith('Foot')]
            stem,=[s for k,s in meshes.items() if k.startswith('Stem')]
            silk,=[s for k,s in meshes.items() if k.startswith('Silk')]
            board=sorted(supports,key=lambda s:s.bounds()[2][1])[2]
            result.append(contact(foot,[board],tolerance=.0005))
            result.append(contact(stem,[foot],tolerance=.0005))
            solids.extend([foot,stem,silk])
            # Real triangle regressions. An inward cut, a raised base and a sideways
            # movement into the neighboring volume must each be independently detectable.
            assert contact(foot.shifted(z=.02),[board])['status']=='floating'
            assert contact(foot.shifted(z=-.01),[board])['status']=='penetration'
            bad=silk.shifted(x=-.075)
            assert any(inspect_pair(bad,b,intersections) for b in solids if b.name.startswith('Volume'))
            assert abs(foot.bounds()[2][0]-placement['shelfTop'])<1e-6
            assert placement['setback']>0 and min(placement['leftClearance'],placement['rightClearance'])>.028
        # Cabinet backs and uprights are obstacles. Exclude the deliberately inset
        # lippings, stiles, cornice and brass inlays from free-object collision tests.
        walls=[meshes[o.name] for o in boards if o.dimensions.z>2.8]
        for a,b in pairs(solids+walls):
            if a in walls and b in walls:
                continue
            issue=inspect_pair(a,b,intersections)
            if issue:
                reviews.append(issue)
    runtime=read(ART/'final/E-capture.json')['info']['inventory']['parts']
    assert [r['name'] for r in runtime]==['Fauteuil','Rayon','Fen','Est']
    assert runtime[0]['geometry']==runtime[2]['geometry']
    # extra() returns the Blender transform. Test both the derived placement record
    # and the browser transform against the independent source in runtime axes.
    basis = Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
    target=np.asarray(basis @ M @ basis.inverted())
    recorded=read(EXT/'placements.json')
    assert np.allclose(recorded['chairMatrix'],target,rtol=0,atol=1e-6)
    delta=np.max(np.abs(np.array(runtime[2]['world']).reshape(4,4).T-target))
    assert delta<.00001
    table={k:Solid(k,**value) for k,value in read(ART/'cold/supports.json').items()}
    for name,support,depth in [('top','post',.026),('post','plinth',.056),('plinth','rug',.024),
                               ('saucer','top',0),('cup','saucer',.006),('book','top',0)]:
        result.append(contact(table[name],[table[support]],kind='inset' if depth else 'resting',depth=depth))
    masks=[]
    for name,part,mask,cx in [('Oat',runtime[0],e.SOURCE/'contact.png',1.73),
                               ('Fen',runtime[2],EXT/'fen-contact.png',-1.73)]:
        # The first twelve patches are shoe / timber / ferrule on each leg.
        T=np.asarray(part['world']).reshape(4,4).T
        shadow=Image.open(mask).convert('L')
        for i in range(4):
            shoe=shape(name+' shoe '+str(i+1),[chairs[i*3]])
            shoe.vertices=[(x,-z,y) for x,y,z,_ in (T@[x,z,-y,1] for x,y,z in shoe.vertices)]
            result.append(contact(shoe,[table['rug']],tolerance=.001))
            bounds=shoe.bounds()
            x,y=[(a+b)/2 for a,b in bounds[:2]]
            u,v=round(((x-cx)/1.7+.5)*191),round(((y-3.45)/1.7+.5)*191)
            masks.append(dict(shoe=shoe.name,x=x,y=y,pixel=[u,v],density=shadow.getpixel((u,v))))
    assert all(r['density']>15 for r in masks)
    # Relighting changed only the cloth islands. The first shelf still uses the exact v2 lamp bake.
    before=np.array(Image.open(e.SOURCE/'indirect.png'))
    after=np.array(Image.open(PUBLIC/'lighting/indirect.png'))
    for chart in volumes+shade:
        x,y,w,h=chart.light_rect
        assert np.array_equal(before[y:y+h,x:x+w],after[y:y+h,x:x+w])
    assert not np.array_equal(before,after)
    report=dict(contacts=result,bookCount=book_count,intersections=reviews,masks=masks,lamp=placement,
                regressions=['lifted 20 mm','buried 10 mm','shade 75 mm left'],runtimeMatrixMaxError=float(delta),
                sourceErrorMm=metadata['chairSourceErrorMm'],lampAndShelfPixelsUnchanged=True,
                failed=[v for v in result if v['status']!='pass'])
    (out/'placement.json').write_text(json.dumps(report,indent=2,default=float)+'\n',encoding='utf8')
    print('Placement summary',len(result),book_count,len(reviews),len(report['failed']),flush=True)
    assert not report['failed'] and not reviews,'Review measured contacts / intersections before approval'


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


if __name__=='__main__':
    validate()
