"""Replay indexed Three.js spans. No geometry queries run during play."""
import gzip, json, sys
from pathlib import Path
from itertools import combinations
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'phase2b3e'))
from supports import split, Solid, contact
from fuel import separation
from placement import overlap_xy

def face(obj,axis):
    # Rotate the physical support direction onto +Z for the triangle solver.
    if axis==2:return obj
    return Solid(obj.name,[(v[(axis+1)%3],v[(axis+2)%3],v[axis]) for v in obj.vertices],obj.faces)

def verify(parts,out):
    def check(obj,support,axis=2,tol=.45,socket=.0):
        a,b=face(parts[obj],axis),face(parts[support],axis)
        gap=separation(b,a)
        status=('unsupported' if gap is None else 'floating' if gap>tol else
                'penetration' if gap < -tol-socket else 'pass')
        out.append(dict(object=obj,support=support,axis='XYZ'[axis],gapMm=gap,
                        toleranceMm=tol,socketMm=socket,status=status))
    out.append(contact(parts['plinth'],[parts['floor']],tolerance=.0003))
    for pair in [('carcass','plinth'),('apron','carcass'),('slab','apron'),('shoe','slab'),
                 ('cup saucer','slab'),('bed','shoe'),('front','bed'),('lid','front')]:
        check(*pair)
    for i in range(14):
        check('door-'+str(i),'carcass',0,socket=.55)
        check('field-'+str(i),'door-'+str(i),0)
        for k in [-1,1]:
            tag=str(i)+'/'+str(k)
            for item in ['stile-','rail-','bead-','filigree-']:
                check(item+tag,'door-'+str(i),0)
            check('boss-'+tag,'field-'+str(i),0,socket=.55)
            check('pull-'+str(i),'boss-'+tag,0,socket=7.1)
    for side in [-1,1]:
        suffix=str(side)
        check('end'+suffix,'bed')
        check('lid','end'+suffix)
        check('lid','lintel'+suffix,socket=.6)
        check('shelf','bar'+suffix+'/0.223')
        check('tray'+suffix,'bed')
        check('paper'+suffix,'tray'+suffix)
        for j in [-1,1]:
            k='pier'+suffix+'/'+str(j)
            check(k,'bed')
            check('lid',k)
        for i in range(3):
            plate=f'plate{side}/{i}'
            check(plate,'shelf')
            check(('tart' if side==-1 else 'opera')+str(i),plate,tol=.5)
    for i in range(5):
        check('croissant'+str(i),'paper-1')
        check('roll'+str(i),'paper1')
        # The turned end caps share the cut plane of each loaf.
        for k in [-1,1]:
            check(f'end{i}/{k}','paper1',tol=.75)
        check('strut-'+str(i),'rosette-'+str(i),0,socket=5.1)
        check('foot rail','strut-'+str(i),0,socket=28)
    for j in range(4):
        check('mount'+str(j),'bed' if j<2 else 'shelf')
    # Check the fixed 6 mm glazing independently of its vertical bearing.
    for name,ax,location in [('front',0,-4.751),('end1',1,.01),('end-1',1,1.23),('shelf',2,1.38)]:
        mid=sum(parts[name].bounds()[ax])*.5
        gap=round((mid-location)*1000,4)
        out.append(dict(object=name,support='glazing channel',gapMm=gap,toleranceMm=.5,
                        status='pass' if abs(gap)<=.5 else 'misaligned'))
    for side in (-1,1):
        # Clearance to the actual counter and bar return, never an inferred room box.
        name='return'+str(side)
        lo,hi=(name,'carcass') if side>0 else ('carcass',name)
        check(hi,lo,1)
    def clearance(a,b,limit):
        distance=round(-1000*overlap_xy(parts[a],parts[b]),3)
        out.append(dict(object=a,support=b,clearanceMm=distance,minimumMm=limit,
                        status='pass' if distance>=limit else 'clipping'))
    for layer in [('plate',),('roll','croissant')]:
        for a,b in combinations([k for k in parts if k.startswith(layer)],2):
            clearance(a,b,0)
    stools=[s for s in parts if s.startswith('stool')]
    assert len(stools)==4
    for key in stools:
        clearance(key,'slab',200)
        clearance(key,'foot rail',100)
    return [r for r in out if r['status']!='pass']

def regression(parts):
    cases=[('croissant0',(0,0,.01),'floating'),('roll1',(0,0,-.005),'penetration'),
           ('plate1/2',(0,0,.008),'floating'),('front',(.008,0,0),'misaligned'),
           ('carcass',(0,0,.014),'floating'),('boss-4/1',(-.006,0,0),'penetration')]
    for name,move,issue in cases:
        changed={**parts,name:parts[name].shifted(*move)}
        failures=verify(changed,[])
        hit=next((r for r in failures if r['object']==name and r['status']==issue),None)
        if not hit:raise AssertionError((name,issue,failures))
        yield hit

def run(folder,baseline):
    data=json.loads(gzip.decompress((folder/'surfaces.json.gz').read_bytes()))
    raw=split(data)
    assert all(len(v)==1 for v in raw.values())
    parts={k:v[0] for k,v in raw.items()}
    checks=[]
    errors=verify(parts,checks)
    if errors:raise AssertionError(errors)
    old=json.loads(baseline.read_text())
    for mode in ['B','W']:
        now=json.loads((folder/(mode+'-capture.json')).read_text())
        assert old['colliders']==now['colliders']
        assert len(now['views'])==10
        for a,b in zip(old['cameras']['views'],now['cameras']['views'],strict=True):
            assert a['id']==b['id']
            for field in ('worldMatrix','projectionMatrix'):
                assert a[field]==b[field]
        for k,v in old['views'].items():
            for field in ('worldMatrix','projectionMatrix','resolution'):
                assert v['camera'][field]==now['views'][k]['camera'][field]
    injected=list(regression(parts))
    proof=dict(spans=len(parts),checks=checks,injected=injected,colliders=len(old['colliders']),
               unchangedViews=list(old['views']),seats=[a['id'] for a in old['cameras']['views']])
    with (folder/'support-report.json').open('x') as f:json.dump(proof,f,indent=2)
    print('Passed',len(checks),'on',len(parts),'spans. Detected',len(injected),'faults.')
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
