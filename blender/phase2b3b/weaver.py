"""Original four-colour knotted field, generated directly on a warp/weft lattice."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from math import pi,cos,sin
R=Path(__file__).resolve().parents[2]
w,h=1744,720
red='#754336'
fig='#532f27'
gold='#bc905f'
olive='#585744'
cream='#d4b487'
indigo='#2d3837'
im=Image.new('RGB',(w,h),red)
d=ImageDraw.Draw(im)
def lozenge(x,y,r,c):
    d.polygon([(x+r,y),(x,y+r),(x-r,y),(x,y-r)],c)
def star(x,y,r,c,count=8):
    d.polygon([(x+cos(j*pi/count)*r*(.54 if j%2 else 1),y+sin(j*pi/count)*r*(.54 if j%2 else 1)) for j in range(count*2)],c)
def medallion(x,y,r,c,s):
    for t,k in [(1,s),(.93,c),(.76,s),(.71,c)]:
        star(x,y,r*t,k)
    for a in range(8):
        t=a*pi/4
        lozenge(x+r*.403*cos(t),y+r*.403*sin(t),r*.102,s)
    star(x,y,r*.33,s)
    lozenge(x,y,r*.115,fig)
for y in range(-24,h+60,96):
    for x in range(8 if y%192!=72 else 104,w+120,192):
        medallion(x,y,57,red if x%192==8 else indigo,gold)
        for j in [-1,1]:
            for k in [-1,1]:
                d.line([(x+j*37,y+k*34),(x+j*64,y+k*34),(x+j*64,y+k*62)],olive,3)
                d.line([(x+j*24,y+k*19),(x+j*51,y+k*46)],gold,2)
                star(x+j*50,y+k*50,15,cream,6)
                lozenge(x+j*50,y+k*50,7,fig)
        star(x+96,y,32,fig)
        star(x+96,y,27,olive)
        star(x+96,y,16,gold)
        lozenge(x+96,y,6,red)
for a,b,c in [(0,4,fig),(4,3,gold),(7,9,olive),(16,2,cream),(18,6,fig),(24,3,gold),(27,41,indigo),(68,4,gold),(72,9,fig),(81,15,olive),(96,3,cream),(99,4,fig)]:
    d.rectangle((a,a,w-1-a,h-1-a),outline=c,width=b)
for v in (0,1):
    for k in (-1,1):
        for i,a in enumerate(range(43,(h if v else w)-40,36)):
            b=(w if v else h)-48 if k>0 else 47
            x,y=(b,a) if v else (a,b)
            star(x,y,18,cream)
            star(x,y,15,red if i%2 else olive)
            lozenge(x,y,6,gold)
        for a in range(88,(h if v else w)-85,14):
            b=(w if v else h)-89 if k>0 else 88
            lozenge(*((b,a) if v else (a,b)),5,gold)
rng=np.random.default_rng(171)
field=np.asarray(im).astype(np.float32)
field=field*.77+np.array([106.,76.,54.])*.23
wear=rng.normal(1,.119,(h,w))+rng.normal(0,.042,(h,1))+rng.normal(0,.034,(1,w))
field=field*wear[:,:,None]
pile=np.array([[.87,1.04],[.98,1.11]],dtype=np.float32)
array=np.repeat(np.repeat(field,2,0),2,1)*np.tile(pile,(h,w))[:,:,None]
Image.fromarray(np.clip(array,0,255).astype('uint8')).save(R/'blender/source-assets/phase2b3b/merino.jpg',quality=92,subsampling=0)
