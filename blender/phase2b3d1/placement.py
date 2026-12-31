"""Metres, right-handed Z up. Support tests run on mesh triangles, never on render frames."""
from dataclasses import dataclass
from itertools import combinations
from math import inf


@dataclass
class Solid:
    name: str
    vertices: list
    faces: list

    def bounds(self):
        return [(min(q),max(q)) for q in zip(*self.vertices)]

    def shifted(self,x=0,y=0,z=0):
        return Solid(self.name,[(a+x,b+y,c+z) for a,b,c in self.vertices],self.faces)


def upper(surface,x,y):
    # Highest intersection of a vertical ray with actual triangles. Includes tilted,
    # annular, stacked and non-rectangular supports. No extrapolation outside a face.
    level=-inf
    for i,j,k in surface.faces:
        a,b,c=surface.vertices[i],surface.vertices[j],surface.vertices[k]
        dx,dy=x-a[0],y-a[1]
        u,v=b[0]-a[0],b[1]-a[1]
        p,q=c[0]-a[0],c[1]-a[1]
        det=u*q-p*v
        if abs(det)<1e-13:
            continue
        s,t=(dx*q-dy*p)/det,(dy*u-dx*v)/det
        if s>=-1e-6 and t>=-1e-6 and s+t<=1.000001:
            level=max(level,a[2]+s*(b[2]-a[2])+t*(c[2]-a[2]))
    return level


def contact(obj,supports,*,points=None,tolerance=.0015,offset=0,depth=0,kind='resting',anchor=None):
    """Select the nearest support at the declared contact samples.
    Positive offset means deliberate clearance. Depth specifies an allowed socket.
    Wall and suspended items need an explicit mount point and matching anchor.
    """
    if kind in ('wall','suspended'):
        if not points or not anchor:
            raise ValueError('Supply an attachment point and anchor')
        from math import dist
        error=dist(points[0],anchor)-offset
        return dict(object=obj.name,kind=kind,support='anchor',gapMm=1000*error,
                    status='pass' if abs(error)<=tolerance else 'detached')
    if kind not in ('resting','inset','offset'):
        raise ValueError(kind)
    if points is None:
        low=obj.bounds()[2][0]
        base={tuple(v) for v in obj.vertices if v[2]<=low+.00015}
        # A hardback can overhang a smaller volume at every corner. Cast additional
        # rays from points that actually lie on its underside, never a box center.
        for indices in obj.faces:
            tri=[obj.vertices[i] for i in indices]
            if max(v[2] for v in tri)>low+.00015:
                continue
            a,b,c=tri
            if abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))<1e-13:
                continue
            base.add(tuple(sum(axis)/3 for axis in zip(*tri)))
        points=sorted(base)
    samples=[]
    for surface in supports:
        if obj is surface:
            continue
        (x0,x1),(y0,y1),_=surface.bounds()
        for x,y,z in points:
            if x0-.00001<=x<=x1+.00001 and y0-.00001<=y<=y1+.00001:
                h=upper(surface,x,y)
                if h!=-inf:
                    samples.append((z-h,surface.name))
    record=dict(object=obj.name,kind=kind,offsetMm=offset*1000,permittedDepthMm=depth*1000,
                toleranceMm=tolerance*1000,vertices=len(points),hits=len(samples))
    if not samples:
        return dict(record,status='unsupported')
    # Restrict supports to the intended parent(s). Higher solids should be tested as obstacles.
    gap,name=min(samples)
    error=gap-offset
    return dict(record,support=name,gapMm=round(gap*1000,4),
                status='floating' if error>tolerance else 'penetration' if error< -depth-tolerance else 'pass')


def hull_xy(solid):
    points=sorted(set((x,y) for x,y,z in solid.vertices))
    def half(seq):
        line=[]
        for p in seq:
            while len(line)>=2:
                a,b=line[-2:]
                if (b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0])+1e-12:
                    break
                line.pop()
            line.append(p)
        return line[:-1]
    return half(points)+half(reversed(points))


def overlap_xy(a,b):
    """Signed footprint overlap of convex hulls on their edge normals, in metres."""
    A,B=hull_xy(a),hull_xy(b)
    result=inf
    for p in (A,B):
        for (x,y),(xx,yy) in zip(p,p[1:]+p[:1]):
            nx,ny=y-yy,xx-x
            length=(nx*nx+ny*ny)**.5
            if length<1e-9:
                continue
            left=[(u*nx+v*ny)/length for u,v in A]
            right=[(u*nx+v*ny)/length for u,v in B]
            result=min(result,max(left)-min(right),max(right)-min(left))
    return result


def pairs(objects):
    bounds=[o.bounds() for o in objects]
    for i,j in combinations(range(len(objects)),2):
        if all(min(a[1],b[1])-max(a[0],b[0])>.0005 for a,b in zip(bounds[i],bounds[j])):
            yield objects[i],objects[j]


def inspect_pair(a,b,intersect,tolerance=.001):
    xy=overlap_xy(a,b)
    if xy<=tolerance:
        return None
    # The convex projection can overstate the overlap of a leaning book, a stem
    # or a vessel. Check triangle pairs before escalating to visual review.
    hits=intersect(a,b)
    if not hits:
        return None
    return dict(objects=[a.name,b.name],projectedOverlapMm=round(xy*1000,3),trianglePairs=hits,status='review')
