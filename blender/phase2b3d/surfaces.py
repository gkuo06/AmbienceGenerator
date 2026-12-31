"""Surface atlas and parameter-space high-to-low normal transfer. Pixel rows run down."""
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT/'blender/source-assets'
W, H = 2048, 1024
SWATCHES = {
    'cord': ((167,124,84),.74,0), 'wood': ((92,48,27),.40,0),
    'brass': ((207,154,79),.36,.86), 'bronze': ((93,63,36),.43,.72),
    'pages': ((201,166,117),.76,0), 'inside': ((59,31,21),.56,0)
}


def unit(x):
    return x / np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)


def field(p, flip=False):
    """Smooth derivatives on the continuous chart, including the seam and poles."""
    du = np.gradient(p,axis=1)
    dv = np.gradient(p,axis=0)
    if np.allclose(p[:,0],p[:,-1],atol=1e-5):
        du[:,0] = du[:,-1] = p[:,1]-p[:,-2]
    if np.allclose(p[0],p[-1],atol=1e-5):
        dv[0] = dv[-1] = p[1]-p[-2]
    for i,j in [(0,1),(-1,-2)]:
        if np.linalg.norm(du[i],axis=1).max()<1e-7:
            du[i] = du[j]
    ns = unit(np.cross(du,dv))*(-1 if flip else 1)
    return unit(du),ns


def resample(g,u,v):
    """Bilinear lookup in a parameter grid, including both boundary rows."""
    x,y = u*(g.shape[1]-1), v*(g.shape[0]-1)
    i,j = np.minimum(x.astype(int),g.shape[1]-2), np.minimum(y.astype(int),g.shape[0]-2)
    a,b = (x-i)[...,None], (y-j)[...,None]
    return (g[j,i]*(1-a)+g[j,i+1]*a)*(1-b)+(g[j+1,i]*(1-a)+g[j+1,i+1]*a)*b


def load(name,sz):
    return np.asarray(Image.open(next(ART.glob('phase2b3*/'+name))).convert('RGB').resize(sz,Image.Resampling.LANCZOS))


def rect(r, u, v):
    x,y,w,h = r
    return np.stack(((x+.5+u*(w-1))/W,(y+.5+v*(h-1))/H),axis=-1)


def swatch(name):
    return (1032+list(SWATCHES).index(name)*64,976,48,36)


def spine(idx):
    return (1024+(idx%12)*64+5,(idx//12)*192+6,54,180)


def board(i):
    return (1032,776+(i%3)*62,750,48)


def globe():
    return (1800,776,238,238)


def encode(array,fmt='WEBP',**opts):
    io = BytesIO()
    Image.fromarray(np.clip(array,0,255).astype(np.uint8)).save(io,format=fmt,**opts)
    return io.getvalue()


class Atlas:
    def __init__(self):
        self.color = np.zeros((H,W,3),np.uint8)
        self.normal = np.full_like(self.color,[128,128,255])
        self.orm = np.full_like(self.color,[255,175,0])
        self.random = np.random.default_rng(30204)
        self.wool = [load('wool_boucle_'+n+'_2k.jpg',(192,192)) for n in ('diff','nor_gl','rough')]
        self.titles = np.asarray(Image.open(ART/'phase2b3b/spines.png').convert('L'))/255
        for name,(color,r,m) in SWATCHES.items():
            self.put(swatch(name),color,rough=r,metal=m)
        # Three strips over the same trunk, + a separate deep side-grain panel.
        timber = [load('dark_wood_'+n+'_2k.jpg',(750,750)) for n in ('diff','nor_gl','rough')]
        for i in range(3):
            sl = slice(135*i+95,135*i+143)
            self.timber(board(i),*[a[sl] for a in timber])
        self.timber((1800,8,238,750),*[a[:,:238] for a in timber])
        self.map_globe()
        # The lamp's 32 parchment seams replace separate 4 mm tubes.
        self.emission = np.zeros_like(self.color)
        x,y,w,h = (1420,973,352,43)
        pleat = np.cos(32*2*np.pi*np.linspace(0,1,w))[None,:,None]
        edge = np.sin(np.linspace(0,np.pi,h))[:,None,None]
        silk = (.87-.13*pleat)*(.78+.22*edge)
        self.put((x,y,w,h),silk*[179,116,52],rough=.69)
        self.emission[y-3:y+h+3,x-3:x+w+3] = np.pad(silk*[255,186,105],((3,3),(3,3),(0,0)),mode='edge')

    def put(self,r,color,normal=(128,128,255),rough=.54,metal=0,margin=5):
        x,y,w,h = r
        orm = np.zeros((h,w,3))
        orm[:,:,0],orm[:,:,1],orm[:,:,2] = 255,np.asarray(rough)*255,np.asarray(metal)*255
        for target,tex in zip([self.color,self.normal,self.orm],[color,normal,orm]):
            img = np.broadcast_to(np.clip(tex,0,255),(h,w,3))
            target[y-margin:y+h+margin,x-margin:x+w+margin] = np.pad(img,((margin,margin),(margin,margin),(0,0)),mode='edge')

    def timber(self,r,c,n,k):
        col = np.asarray(c,dtype=float)
        # Oiled fumed walnut, keep the photographed figure and pores.
        col = (col-col.mean(axis=(0,1)))*.64+[79,45,29]
        if r[0]==1800:
            col *= .67
        self.put(r,col,128+(n.astype(float)-128)*[.62,.62,1],.26+.35*k[...,0]/255)

    def upholstery(self,num,high,low,lu,lv,flip):
        r = [(8,648,496,368),(520,648,496,368),(8,8,1008,624)][num]
        _,_,w,h = r
        u,v = np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h))
        # Both meshes use the same surface parameters. This avoids misses in the folded shell.
        t0,n0 = field(low,flip)
        _,n1 = field(high,flip)
        a,b = np.interp(u,lu,np.linspace(0,1,len(lu))),np.interp(v,lv,np.linspace(0,1,len(lv)))
        n = unit(resample(n0,a,b))
        t = unit(resample(t0,a,b))
        bitan = unit(np.cross(n,t))*(-1 if flip else 1)
        dense = unit(resample(n1,u,v))
        residual = np.stack([np.sum(dense*q,axis=2) for q in (t,bitan)],axis=-1)
        # Boucle yarn variation from the approved material. Filter below the chart's Nyquist limit.
        U = np.floor(u*(12 if num==2 else 6)*192).astype(int)%192
        V = np.floor(v*(9 if num==2 else 5)*192).astype(int)%192
        c,no,k = [a[V,U].astype(float) for a in self.wool]
        weave = (c-c.mean(axis=(0,1))) * .082 + self.random.normal(0,3.6,(h,w,1))
        col = [165,142,127]+weave
        nxy = np.clip(residual,-.52,.52)+(no[...,:2]-128)*[.0026,-.0026]
        norm = unit(np.dstack([nxy,np.ones((h,w))]))
        self.put(r,col,128+127*norm,.46+.43*k[...,0]/255,margin=7)
        return r

    def binding(self,index,c):
        # Transfer the volumes' raised bands, title foil and tooling into a shared relief.
        r = spine(index)
        _,_,w,h = r
        x,y = np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h))
        pattern = np.zeros_like(x)
        for d in ([.08,.13,.36,.88,.915] if index%4==0 else [.095,.871,.921] if index%4==1 else [.084,.89]):
            pattern = np.maximum(pattern,np.exp(-((y-d-.006)/.008)**2))
        gilt = (pattern*(1 if index%3 else 0))
        if index%3==2:
            gilt = np.maximum(gilt,((np.minimum(abs(x-.093),abs(x-.89))<.012)&(y>.465)&(y<.796)) |
                              ((np.minimum(abs(y-.47),abs(y-.787))<.004)&(x>.093)&(x<.89)))
        if index%3!=1:
            gilt = np.maximum(gilt,((x-.5)**2/.084**2+(y-.239)**2/.025**2<1))
        # The Blender print mixes a transparent shader with foil through this inverted mask.
        tx = (np.clip((x-.038)/.924,0,1)+index%4)/4
        ty = (np.clip((y-.524)/.246,0,1)+index%24//4)/6
        foil = 1-resample(self.titles[...,None],tx,1-ty)[...,0]
        gilt = np.maximum(gilt,foil*((y>.524)&(y<.77)&(x>.038)&(x<.962)))
        grit = self.random.normal(0,5,(h,w))
        dye = (np.array(c)**(1/2.2)*255)[None,None,:]+grit[...,None]
        dye *= (1-.39*np.exp(-((np.minimum(x,1-x)-.052)/.025)**2))[...,None]
        col = dye+(np.array([224,174,91])-dye)*gilt[...,None]
        dy,dx = np.gradient(pattern*.58+gilt*.27+grit*.006)
        no = unit(np.dstack([-dx,-dy,np.ones_like(x)]))
        self.put(r,col,128+127*no,.58-.27*gilt,.79*gilt)

    def map_globe(self):
        # The same invented archipelago as library.globe, inked on the simplified sphere.
        r = globe()
        _,_,w,h = r
        a,b = np.meshgrid(np.linspace(-np.pi,np.pi,w),np.linspace(-np.pi/2,np.pi/2,h))
        land = np.zeros_like(a,dtype=bool)
        for i,(x,y,p,q) in enumerate([(-1.6,.47,.54,.42),(-1.33,-.12,.23,.51),(-.31,.54,.5,.24),(-.13,.1,.22,.38),(-2.84,.14,.48,.52),(.93,-.42,.81,.27),(-1.8,-.84,.21,.13)]):
            X,Y = (a-x)/p,(b-y)/q
            t = np.arctan2(Y,X)
            land |= np.hypot(X,Y)<.87+.07*np.cos(t*7+i)+.1*np.sin(t*12)+.061*np.cos(23*t)
        col = np.where(land[...,None],[66,94,71],[170,116,62])+self.random.normal(0,5,(h,w,1))
        lines = (abs(np.sin(a*8))<.073)|(abs(np.sin(b*8))<.08)
        col[lines] = [219,169,86]
        self.put(r,col,rough=.48,metal=lines*.68)

    def textures(self):
        rm = np.asarray(Image.fromarray(self.orm).resize((1024,512)))
        return [encode(self.color,quality=89),encode(self.normal,quality=91),encode(rm,lossless=True),
                encode(np.asarray(Image.fromarray(self.emission).resize((1024,512))),lossless=True)]
