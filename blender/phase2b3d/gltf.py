"""Narrow glTF 2.0 writer. Two indexed batches, one PBR atlas, optional lighting on UV1."""
import json
import struct
import numpy as np

from irradiance import SIZE


def export(charts,maps):
    buf = bytearray()
    doc = dict(asset=dict(version='2.0',generator="L'hiver 2B.3D"),scene=0,scenes=[dict(nodes=[0,1])],
               nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[],textures=[],images=[],
               samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
               extensionsUsed=['EXT_texture_webp'],extensionsRequired=['EXT_texture_webp'])

    def store(data):
        idx = len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        buf.extend(data)
        buf.extend(b'\0'*(-len(buf)%4))
        return idx

    def accessor(a,code,fmt,normalized=False,bounds=False):
        a = np.asarray(a,dtype=fmt)
        idx = len(doc['accessors'])
        v = dict(bufferView=store(a.tobytes()),componentType=code,count=len(a),
                 type='SCALAR' if a.ndim==1 else 'VEC'+str(a.shape[1]))
        if normalized:
            v['normalized'] = True
        if bounds:
            v.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        doc['accessors'].append(v)
        return idx

    for i,(data,name) in enumerate(zip(maps,['Boucle and walnut','Surface relief','Binding and ferrules','Parchment'])):
        doc['images'].append(dict(bufferView=store(data),mimeType='image/webp',name=name))
        doc['textures'].append(dict(sampler=0,extensions={'EXT_texture_webp':dict(source=i)}))
    doc['materials'].append(dict(name='Salon',normalTexture=dict(index=1),
        emissiveFactor=[1,.90,.80],emissiveTexture=dict(index=3),
        pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2))))
    stats = {}
    for i,group in enumerate(['Fauteuil','Rayon']):
        parts = [c for c in charts if c.group==group]
        pos,norm,uv0,uv1,faces = [],[],[],[],[]
        count = 0
        for c in parts:
            pos.append(c.p.reshape(-1,3))
            norm.append(c.n.reshape(-1,3))
            uv0.append(c.uv.reshape(-1,2))
            uv1.append(c.light_uv(SIZE).reshape(-1,2))
            faces.append(c.f+count)
            count += len(pos[-1])
        # Blender to glTF, Z up -> Y up. No additional rotation at runtime.
        def basis(x):
            return np.concatenate(x)[:,[0,2,1]]*[1,1,-1]
        p = basis(pos)
        n = basis(norm)
        f = np.concatenate(faces)
        assert count<65536 and np.isfinite(p).all() and np.min(np.linalg.norm(n,axis=1))>.999
        attrs = dict(POSITION=accessor(p,5126,'<f4',bounds=True),NORMAL=accessor(n,5126,'<f4'))
        for k,tex in enumerate([uv0,uv1]):
            t = np.concatenate(tex)
            assert t.min()>=0 and t.max()<=1
            attrs['TEXCOORD_'+str(k)] = accessor(np.rint(t*65535),5123,'<u2',True)
        primitive = dict(attributes=attrs,indices=accessor(f.flatten(),5123,'<u2'),material=0)
        doc['meshes'].append(dict(primitives=[primitive],name=group))
        doc['nodes'].append(dict(mesh=i,name=group))
        stats[group] = dict(vertices=count,triangles=len(f),min=p.min(axis=0).tolist(),max=p.max(axis=0).tolist())
    doc['buffers'] = [dict(byteLength=len(buf))]
    js = json.dumps(doc,separators=(',',':')).encode()
    js += b' '*(-len(js)%4)
    data = struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(buf),len(js),0x4e4f534a)
    data += js+struct.pack('<II',len(buf),0x004e4942)+buf
    return data,stats
