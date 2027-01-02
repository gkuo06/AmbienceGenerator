"""Build the two west atlases. RGB base colour, linear RG slope and B roughness."""
from pathlib import Path
import sys, os, subprocess, hashlib, json
from PIL import Image
import numpy as np

base=Path(__file__).resolve().parents[1]/'source-assets'
work,dst=map(Path,sys.argv[1:3])
work.mkdir(exist_ok=False,parents=True)
dst.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(296)
size=1024
rgb=Image.new('RGB',(size,size),'white')
cut=Image.new('RGB',(size,size),(128,128,135))
sources={}
def load(name,w,h=None):
    p=base/name
    sources[name]=hashlib.sha256(p.read_bytes()).hexdigest()
    return np.array(Image.open(p).convert('RGB').resize((w,h or w),Image.Resampling.LANCZOS),dtype=float)

def texture(x,y,color,rough,height=None,normal=None):
    img=Image.fromarray(np.clip(color,0,255).astype('uint8'))
    rgb.paste(img,(x,y))
    v=np.zeros_like(color)
    v[:,:,:2]=128
    if normal is not None:v[:,:,:2]=normal[:,:,:2]
    elif height is not None:
        dy,dx=np.gradient(height)
        v[:,:,0]-=dx
        v[:,:,1]+=dy
    v[:,:,2]=rough
    cut.paste(Image.fromarray(np.clip(v,0,255).astype('uint8')),(x,y))

wood=lambda channel:load('phase2b3a/dark_wood_'+channel+'_2k.jpg',512)
texture(0,0,wood('diff')*[1,1.23,1.32]+[6,6,6],np.clip(wood('rough')[:,:,0]*.75+18,83,166),
        normal=(wood('nor_gl')-128)*.75+128)
food=lambda channel:load('phase2b3b/textures/croissant_'+channel+'_2k.jpg',512)
arm=food('arm')
texture(512,0,food('diff')*(.29+.71*arm[:,:,:1]/255),arm[:,:,1]*.75+16,
        normal=(food('nor_gl')-128)*1.44+128)

def noise(w,h,n):
    a=rng.normal(0,1,(max(h//n,2),max(w//n,2))).astype('float32')
    return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))

# Thin calcite seams in a cooler polished ground. Decouple the reflection
# broadening from the vein colour so the cut surface stays nearly flat.
y,x=np.mgrid[:256,:1024]
field=sum(noise(1024,256,2**k)*1.68**k for k in range(7))
fine=noise(1024,256,4)
grain=noise(1024,256,1)
seam=0
for slope,shift in [(.56,7),(-1.8,136),(.7,83)]:
    f=(x+slope*y+field*1.44+shift+noise(1024,256,16)*3)%370-185
    seam+=np.exp(-abs(f)*.66)*55+np.exp(-abs(f)*.12)*12
stone=field*.23+grain*4+fine*2+(seam*(.7+grain*.15))
texture(0,512,stone[:,:,None]*[1.06,1,.92]+[37,36,42],np.clip(73+grain*6+field*.13,51,86),grain*3+fine*4)

for i in range(4):
    v=load('phase2b3c/card%d.png'%i,256,72)
    texture(i%2*256,768+i//2*72,v,172)
# Folded, egg-washed pastry and the two spirals visible at a cut end.
y,x=np.mgrid[:128,:256]
flour=noise(256,128,2)
folds=y+3*noise(256,128,28)+.45*flour+2*np.sin(x/27)
roll=12*np.cos(folds*.78)+13*flour-52*np.exp(-abs((folds%9)-4.5)*2.2)+6*noise(256,128,7)
texture(512,768,roll[:,:,None]*[1,.91,.7]+[170,91,35],105+flour*18,roll*1.28)
y,x=np.mgrid[-64:64,-64:64]
d=np.hypot(x,(y-4)*1.19)
a=np.arctan2(y,x)
r=d+np.sin(a*3)*1.45+noise(128,128,6)*1.28+a/np.pi*3.5
crease=np.sin(2*np.pi*r/7)
choc=np.minimum(np.hypot(x-26,y-8),np.hypot(x+26,y-8))
v=29*crease-33*(crease<-.36)+noise(128,128,1)*14
color=v[:,:,None]*[1,.91,.55]+[191,109,45]
color[choc+noise(128,128,2)*1.8<12]*=[.24,.14,.12]
texture(768,768,color,149,v*.88)
fruit=np.cos(np.minimum(3.14,np.hypot((x+np.floor(y/21)*7+noise(128,128,7)*2)%15-7,(y+noise(128,128,6)*2)%21-10)*.314))
texture(896,768,fruit[:,:,None]*[60,19,16]+[144,16,27],89-fruit*17,fruit*82)
# Linen tray. Crumbs are pigment and micro-relief only.
linen=rng.normal(0,4,(112,256))
for i in range(286):
    linen[rng.integers(0,111),rng.integers(0,255)]-=rng.random()*125
texture(0,912,linen[:,:,None]*[.77,1,1]+[218,195,167],173,linen*.28)
# The opéra cut is an atlas strip. Thin ganache and coffee buttercream bands.
a=np.array([[64,27,18],[112,67,34],[237,176,100],[80,38,24],[203,136,78],
           [247,195,125],[94,52,25],[229,169,100],[65,31,20]])
layer=np.repeat(a,[13,5,15,15,10,17,12,14,11],axis=0)[:,None,:]+noise(256,112,1)[:,:,None]*12
texture(256,912,layer,129,layer[:,:,1]*.14)
# Keep the neutral area free of bleed for porcelain, brass and milk glass.
for name,plate in [('fond',rgb),('grain',cut.resize((512,512),Image.Resampling.LANCZOS))]:
    p=work/(name+'.png')
    plate.save(p)
    for key,width,q in [(name,plate.width,94),('entry-'+name,384 if name=='fond' else 192,88)]:
        with (dst/(key+'.webp')).open('xb') as f:
            plate.resize((width,width),Image.Resampling.LANCZOS).save(f,'WEBP',method=6,quality=q)
    if '--blocks' in sys.argv:
        target=dst/(name+'.ktx2')
        if target.exists(): raise FileExistsError(target)
        args=[os.getenv('BASISU','basisu'),'-ktx2','-uastc','-uastc_rdo_l','1.65','-mipmap','-no_multithreading']
        if name=='grain':args+=['-linear']
        subprocess.run(args+['-file',str(p),'-output_file',str(target)],check=True)
if '--blocks' in sys.argv:
    files={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
           for p in sorted(dst.iterdir()) if p.suffix in ['.glb','.webp','.ktx2']}
    with (dst/'edition.json').open('x',encoding='utf8',newline='\n') as f:
        json.dump(dict(inputs=sources,files=files),f,indent=2)
        f.write('\n')
for p in dst.iterdir():print(p.name,p.stat().st_size)
