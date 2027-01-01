"""Geometry replay from a private capture. Coordinates in metres (x, -z, y)."""
import sys
from pathlib import Path
import gzip
import json
from collections import defaultdict
import numpy as np

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'blender/phase2b3d1'))
from placement import Solid,contact
import inventory

def split(data):
    groups=defaultdict(list)
    for mesh in data['shapes']:
        p=np.array(mesh['points'])
        for span in mesh['spans']:
            start=span['start']
            indices=mesh['indices'][start:start+span['count']]
            vertices,index=np.unique(indices,return_inverse=True)
            name=span['name']
            groups[name].append(Solid(name,p[vertices].tolist(),index.reshape(-1,3).tolist()))
    return groups


def run(folder):
    data=json.loads(gzip.decompress((folder/'surfaces.json.gz').read_bytes()))
    parts=split(data)
    def get(key):return parts[key][0]
    prior=inventory.read(inventory.ART/'physical/validated/placement.json')
    assert not prior['failed'] and len(prior['contacts'])==180
    assert inventory.validate()==inventory.read(inventory.ART/'release.json')
    baseline=inventory.read(ROOT/'artifacts/phase2b3e/baseline/B-capture.json')
    compare=inventory.read(folder/'C-capture.json')
    assert baseline['colliders']==compare['colliders']
    reports=[]
    for a,b in [('Merino','floor'),('pedestal','Merino'),('table','pedestal'),('urn','floor'),
                ('saucer','table'),('cup','saucer'),('boards','table'),('pages','boards'),('temple','table')]:
        for part in (parts[a] if a=='temple' else [get(a)]):
            reports.append(contact(part,[get(b)],tolerance=.0005))
    reports.append(contact(get('Les neiges'),[parts['boards'][1]],kind='offset',offset=.00014,tolerance=.0001))
    for name,rel in [('cup','saucer'),('boards','table'),('pedestal','Merino')]:
        assert contact(get(name).shifted(z=.01),[get(rel)])['status']=='floating'
        assert contact(get(name).shifted(z=-.009),[get(rel)])['status']=='penetration'
    from fuel import separation,members
    fuel=sorted(members(parts)[0],key=lambda a:a.bounds()[2][0])
    priorData=json.loads(gzip.decompress((ROOT/'artifacts/phase2b3e/review/surfaces.json.gz').read_bytes()))
    assert data['placements']==priorData['placements']
    m=inventory.read(ROOT/'public/assets/hearth/phase2b3d1/v1/extension/placements.json')
    assert np.allclose(data['placements']['Fen'],np.array(m['chairMatrix']).T.flatten(),atol=1e-6)
    for id in ['Fauteuil','Rayon','Est']:
        assert np.allclose(data['placements'][id],np.eye(4).flatten())
    assert get('Merino').bounds()[2]==(0.,.028)
    assert get('urn').bounds()[1][1]<5.48
    assert get('urn').bounds()[0][1]<5.23
    # No object in the reading group reaches into its neighbour's footprint.
    for a,b in [('saucer','boards'),('handle','boards'),('rim','boards'),('rim','saucer')]:
        for obj in parts[a]:
            assert separation(get(b),obj)==None,(a,b)
    sockets={}
    for key in ['Runtime_Brass','Runtime_Iron']:
        sockets[key]=get(key).bounds()
    assert abs(sockets['Runtime_Iron'][2][1]-.405)<.00005
    assert sockets['Runtime_Brass'][2][0]<.405
    for item in parts['panel']:
        assert abs(item.bounds()[0][1]-5.27)<.00001

    stack=[]
    for i,item in enumerate(fuel):
        stack.append(dict(object=item.name,bounds=item.bounds(),gaps={k.name:separation(k,item) for k in [get('Runtime_Iron'),*fuel[:i]]}))
    result=dict(sockets=sockets,contacts=reports,regressions=6,retained=len(prior['contacts']),books=prior['bookCount'],
                lamp=prior['lamp'],fuel=stack,placements=data['placements'])
    print('Contacts',[(s['object'],s['gapMm'],s['status']) for s in reports])
    print('Fuel',[(s['object'],s['gaps']) for s in stack])
    assert all(row['status']=='pass' for row in reports)
    assert len(fuel)==5
    for log in stack:
        assert abs(min(x for x in log['gaps'].values() if x is not None))<.15,log

    with (folder/'supports.json').open('x') as f:
        json.dump(result,f,indent=2)

if __name__=='__main__':
    run(Path(sys.argv[1]))
