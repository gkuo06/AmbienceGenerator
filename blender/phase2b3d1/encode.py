"""Strip embedded images once. Transcode opaque surfaces, keep light and visibility independent."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'public/assets/hearth/phase2b3d/v2'
PRINT = 'blender/source-assets/phase2b3a/print0.jpg'
PRINT_TILE = 1413, 200, 118, 87
JADE = 1413, 310, 84, 48


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unpack(blob):
    n = struct.unpack_from('<I', blob, 12)[0]
    return json.loads(blob[20:20+n]), blob[28+n:]


def geometry(blob, single=False):
    """Copy the selected indexed attributes byte-for-byte. Discard even unused buffer ranges."""
    doc, body = unpack(blob)
    packed = bytearray()
    views, accessors = [], []
    for field in ('textures','images','samplers','extensionsUsed','extensionsRequired'):
        del doc[field]
    doc['materials'] = [{'name':'Hearth surface slot'}]
    if single:
        doc['meshes'] = [doc['meshes'][1]]
        doc['meshes'][0]['name'] = 'Est'
        doc['nodes'] = [{'mesh':0,'name':'Est'}]
        doc['scenes'][0]['nodes'] = [0]
    for mesh in doc['meshes']:
        p, = mesh['primitives']
        for obj, key in [(p,'indices'), *((p['attributes'],k) for k in p['attributes'])]:
            acc = doc['accessors'][obj[key]].copy()
            view = doc['bufferViews'][acc['bufferView']].copy()
            s = view.get('byteOffset',0)
            view['byteOffset'] = len(packed)
            packed.extend(body[s:s+view['byteLength']])
            packed.extend(bytes(-len(packed)%4))
            acc['bufferView'] = len(views)
            views.append(view)
            obj[key] = len(accessors)
            accessors.append(acc)
    doc.update(bufferViews=views,accessors=accessors,buffers=[dict(byteLength=len(packed))])
    doc['asset']['generator'] = 'Winter Bookshop 2B.3D.1'
    j = json.dumps(doc,separators=(',',':')).encode()
    j += b' '*(-len(j)%4)
    return struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(packed),len(j),0x4e4f534a)+j+struct.pack('<II',len(packed),0x004e4942)+packed


def surfaces(source):
    doc, body = unpack(source)
    catalog = json.loads((ROOT/'scripts/handoff/approved.json').read_text())['assets']
    assert digest(ROOT/PRINT)==catalog[PRINT]
    for i,item in enumerate(doc['images']):
        view = doc['bufferViews'][item['bufferView']]
        start = view['byteOffset']
        original = body[start:start+view['byteLength']]
        image = Image.open(io.BytesIO(original)).convert('RGB')
        # Title slots 18 and 19 are unused in the approved first bay.
        if i<3:
            factor = 2 if i==2 else 1
            for tile,color in [(PRINT_TILE,None),(JADE,(97,139,122))]:
                x,y,w,h = (v//factor for v in tile)
                patch = (Image.new('RGB',(w,h),(128,128,255)) if i==1 else
                         Image.new('RGB',(w,h),(255,148 if color is None else 67,0)) if i==2 else
                         Image.new('RGB',(w,h),color) if color else
                         ImageOps.fit(Image.open(ROOT/PRINT).convert('RGB'),(w,h)))
                for dx,dy in [(-2,0),(2,0),(0,-2),(0,2),(0,0)]:
                    image.paste(patch,(x+dx,y+dy))
        yield image


def build(out,encoder,probes):
    out.mkdir(parents=True,exist_ok=False)
    if probes:
        probes.mkdir(parents=True,exist_ok=False)
    inv = json.loads((SOURCE/'inventory.json').read_text())
    for name,record in inv['files'].items():
        assert digest(SOURCE/name)==record['sha256']
    src = (SOURCE/'salon.glb').read_bytes()
    (out/'pair.glb').write_bytes(geometry(src))
    def encode(name,img,filename,etc=False):
        with tempfile.TemporaryDirectory() as temp:
            png = Path(temp)/'plate.png'
            img.save(png)
            flags = ['-q','240','-comp_level','2'] if etc else ['-uastc','-uastc_level','2','-ktx2_zstandard_level','12']
            if name!='oak':
                flags += ['-linear','-mip_linear']
            if name=='normal':
                flags += ['-mip_renorm']
            subprocess.run([str(encoder),'-ktx2','-mipmap','-no_alpha','-max_threads','4',
                            *flags,'-file',str(png),'-output_file',str(filename)],check=True)
            assert filename.read_bytes().startswith(b'\xabKTX 20')
    for name,img in zip(['oak','normal','finish','silk'],surfaces(src)):
        if name=='silk':
            img.resize((512,256),Image.Resampling.LANCZOS).save(out/'silk.webp',lossless=True)
            if probes:
                img.resize((256,128)).save(probes/'small-silk.webp',lossless=True)
                img.save(probes/'full-silk.webp',lossless=True)
            continue
        img.save(out/(name+'.webp'),lossless=True)
        encode(name,img,out/(name+'.ktx2'))
        if probes:
            encode(name,img,probes/('etc-'+name+'.ktx2'),True)
            encode(name,img.resize((img.width//2,img.height//2)),probes/('small-'+name+'.ktx2'))
    if probes:
        with Image.open(SOURCE/'indirect.png') as im:
            Image.merge('RGBA',[c.resize((384,384)) for c in im.split()]).save(probes/'small-indirect.png')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    parser.add_argument('basisu',type=Path)
    parser.add_argument('--probes',type=Path)
    a = parser.parse_args()
    build(a.output,a.basisu,a.probes)
