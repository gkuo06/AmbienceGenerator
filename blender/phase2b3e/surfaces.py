"""Bake the 3B knot field and 3A walnut into repeatable GPU and compatibility plates."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WOOD = ROOT/'blender/source-assets/phase2b3a/dark_wood_diff_2k.jpg'
RUG = ROOT/'blender/source-assets/phase2b3b/merino.jpg'


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def rgb(v):
    return Image.fromarray(np.clip(v,0,255).astype('uint8'))


def parquet(source):
    # A periodic 5:1 butt-joint tiling on two perpendicular 120 mm lattices.
    # Across either tile axis u and v move exactly 20 cells. Longitudinal
    # grain coordinates, board ID and distance to the bevel wrap together.
    z,x = (np.indices((1024,1024),dtype=np.float32)+.5)*20/1024
    u,v = x+z,z-x
    a,b = np.floor(u).astype(int),np.floor(v).astype(int)
    d = (a-b)%10
    along = np.where(d<5,d+u%1,9-d+v%1)
    across = np.where(d<5,v%1,u%1)
    row = np.where(d<5,b,a)
    index = row%20+20*((np.where(d<5,a-d,b-9+d)-row)%20//10)+40*(d>=5)
    rng = np.random.default_rng(3001)
    def noise(low,high):
        return rng.uniform(low,high,80)[index]
    tx = (along*122+noise(0,2048)).astype(int)%2048
    ty = (across*122+noise(0,2048)).astype(int)%2048
    wood = np.asarray(source)[ty,tx].astype(float)
    edge = np.minimum(np.minimum(along,5-along),np.minimum(across,1-across))
    joint = np.minimum(1,edge*25)
    color = (wood*.81+np.array([20,15,11]))*noise(.79,1.2)[:,:,None]
    color *= (.42+.58*joint)[:,:,None]
    height = .75*joint + .0018*wood[:,:,1]
    dx,dz = (np.roll(height,1,axis=i)-np.roll(height,-1,axis=i) for i in [1,0])
    # RG slope and blue micro-roughness. Three expects roughness on G,
    # so the material consumes a single custom sample for both responses.
    return rgb(color),rgb(np.stack([128+dx*54,128+dz*54,noise(90,133)+29*(1-joint)+wood[:,:,1]*.13],axis=2))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('basisu')
    p.add_argument('output',type=Path)
    a=p.parse_args()
    out=a.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    pins=json.loads((ROOT/'scripts/handoff/approved.json').read_text())['assets']
    for file in (WOOD,RUG):
        assert pins[file.relative_to(ROOT).as_posix()]==digest(file)
    wood=Image.open(WOOD).convert('RGB')
    rug=Image.open(RUG).convert('RGB').resize((2048,848),Image.Resampling.LANCZOS)
    boards,finish=parquet(wood)
    with tempfile.TemporaryDirectory() as temp:
        for name,img in [('salon',boards),('merino',rug),('cut',finish),
                         ('veneer',wood.crop((188,95,1716,1623)).resize((768,768)))]:
            img.save(out/(name+'.webp'),quality=91,lossless=name=='cut',method=6)
            if name in ('cut','veneer'):
                continue
            src=Path(temp)/(name+'.png')
            img.save(src)
            subprocess.run([a.basisu,'-ktx2','-mipmap','-no_alpha','-max_threads','4',
                '-uastc','-uastc_level','2','-ktx2_zstandard_level','12','-file',str(src),
                '-output_file',str(out/(name+'.ktx2'))],check=True)
    print({p.name:p.stat().st_size for p in out.iterdir()})


if __name__=='__main__':
    main()
