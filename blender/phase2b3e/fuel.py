"""Solve vertical placement on the XY projection of actual browser triangles (Z up).
Generate a tiny transform and vertex-run patch. Leave the fireplace GLB untouched."""
import sys, json, gzip, math, hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from supports import Solid, split, ROOT


def separation(lower,upper):
    """Minimum vertical separation. A linear height difference reaches its
    extremum at an included vertex or projected edge crossing."""
    bottom=np.array(lower.vertices)[lower.faces]
    top=np.array(upper.vertices)[upper.faces]
    left,right=bottom[:,:,:2].min(1),bottom[:,:,:2].max(1)
    def det(u,v):return u[...,0]*v[...,1]-u[...,1]*v[...,0]
    def area(q):return det(q[:,1]-q[:,0],q[:,2]-q[:,0])
    a,b=[],[]
    for t in top:
        hits=(left<=t[:,:2].max(0)).all(1)&(right>=t[:,:2].min(0)).all(1)
        if hits.any():
            a.append(bottom[hits])
            b.append(np.broadcast_to(t,(int(hits.sum()),3,3)))
    if not a:return None
    a,b=np.concatenate(a),np.concatenate(b)
    keep=(abs(area(a))>1e-12)&(abs(area(b))>1e-12)
    a,b=a[keep],b[keep]
    if not len(a):return None
    found=[]
    def accept(condition,data):
        if condition.any():found.append(float(data[condition].min()))
    for q,t,sign in [(a,b,1),(b,a,-1)]:
        x=t-q[:,:1]
        u,v=q[:,1:2]-q[:,:1],q[:,2:]-q[:,:1]
        s=det(x,v)/det(u,v);r=det(u,x)/det(u,v)
        accept((s>=-1e-7)&(r>=-1e-7)&(s+r<=1.0000001),sign*(x[...,2]-s*u[...,2]-r*v[...,2]))
    u,v=np.roll(a,-1,axis=1)-a,np.roll(b,-1,axis=1)-b
    for j in range(3):
        x=b-a[:,j:j+1]
        w=u[:,j:j+1]
        divisor=det(w,v)
        use=abs(divisor)>1.e-14
        divisor[~use]=1
        s,r=det(x,v)/divisor,det(x,w)/divisor
        accept(use&(s>=0)&(r>=0)&(s<=1)&(r<=1),x[...,2]+v[...,2]*r-w[...,2]*s)
    return None if not found else round(1000*min(found),4)


def members(parts):
    vertex={}
    parent=[]
    triangles=[]
    def root(a):
        while a!=parent[a]:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    for name in ('SplitOak','Bark','EndGrain','Charcoal'):
        mesh=parts['Runtime_'+name][0]
        for face in mesh.faces:
            tri=[]
            for i in face:
                key=tuple(round(v,5) for v in mesh.vertices[i])
                index=vertex.setdefault(key,len(vertex))
                if index==len(parent):parent.append(index)
                tri.append(index)
                parent[root(index)]=root(tri[0])
            triangles.append(tri)
    groups={}
    for tri in triangles:groups.setdefault(root(tri[0]),[]).append(tri)
    points=np.array(list(vertex))
    solids={}
    timber=set()
    for key,tri in groups.items():
        ids,idx=np.unique(tri,return_inverse=True)
        solids[key]=Solid('split '+str(len(timber)+1),points[ids].tolist(),idx.reshape(-1,3).tolist())
        if np.ptp(points[ids,0])>.35 and points[ids,2].min()<.75:
            timber.add(key)
    return [solids[i] for i in solids if i in timber],solids,timber,lambda v:root(vertex[tuple(round(t,5) for t in v)])


def main(folder):
    data=json.loads(gzip.decompress((folder/'surfaces.json.gz').read_bytes()))
    parts=split(data)
    fuel,solids,ids,key=members(parts)
    print([(f.name,np.mean(f.bounds(),axis=1).round(3).tolist()) for f in fuel])
    assert len(fuel)==5
    def closest(point):
        return min(ids,key=lambda k:np.linalg.norm(np.array(solids[k].vertices)-point,axis=1).min())
    # Identify the separate thin radial end checks by dimensions.
    owners={k:k for k in ids}
    for k,item in solids.items():
        if k in ids:continue
        v=np.array(item.vertices)
        if v[:,2].max()>.31 and len(item.faces)==96 and np.ptp(v,axis=0).max()<.12:
            owners[k]=closest(v.mean(0))
    assert len(owners)-len(ids)==30
    offsets={'split 1':(-.17,5.306,-.29),'split 2':(.134,5.552,.288),
             'split 3':(-.217,5.398,.259),'split 4':(-.10,5.694,.292),'split 5':(.519,5.477,-.435)}
    parents=[parts['Runtime_Iron'][0]]
    patch={}
    for f in [fuel[0],fuel[1],fuel[3],fuel[2],fuel[4]]:
        x,y,a=offsets[f.name]
        c,s=math.cos(a),math.sin(a)
        matrix=np.array([[c,-s,0],[s,c,0],[0,0,1]])
        vertices=np.array(f.vertices)@matrix.T
        u,v,_=(vertices.min(0)+vertices.max(0))*.5
        x-=u;y-=v
        trial=Solid(f.name,(vertices+[x,y,0]).tolist(),f.faces)
        gaps={q.name:separation(q,trial) for q in parents}
        h=-min(d for d in gaps.values() if d!=None)*.001
        target=trial.shifted(z=h)
        parents.append(target)
        print(f.name,gaps,h,[round(b,3) for p in target.bounds() for b in p])
        patch[f.name]=dict(transform=[x,h,-y,a],runs={})
    for name in ('SplitOak','Bark','EndGrain','Charcoal'):
        mesh=next(m for m in data['shapes'] if m['id']=='Runtime_'+name)
        for i,p in enumerate(mesh['points']):
            k=key(p)
            if k not in owners:continue
            runs=patch[solids[owners[k]].name]['runs'].setdefault(mesh['id'],[])
            if runs and runs[-1][1]==i:runs[-1][1]+=1
            else:runs.append([i,i+1])
    payload=dict(source=hashlib.sha256((ROOT/'public/assets/fireplace/fireplace-v1.glb').read_bytes()).hexdigest(),logs=patch)
    with Path(sys.argv[2]).open('x') as f:json.dump(payload,f,separators=(',',':'))
    with Path(sys.argv[2]).open('a') as f:f.write('\n')
if __name__=='__main__':main(Path(sys.argv[1]))
