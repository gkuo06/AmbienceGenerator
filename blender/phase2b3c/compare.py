"""Compare two full Camera A renders and emphasize the west counter at matched scale."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,os,sys
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/phase2b3c'

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def compare(folder):
    records={}
    w,h=1920,1080
    im=Image.new('RGB',(w+96,964),'#f7f4ec')
    d=ImageDraw.Draw(im)
    def font(k,t='georgia'):
        return ImageFont.truetype(str(Path(os.environ['WINDIR'])/'Fonts'/(t+'.ttf')),k)
    d.text((32,19),'L’hiver   /   À l’entrée',font=font(39),fill='#163f36')
    d.text((w+64,35),'CAMERA A     /     1920 × 1080     /     CYCLES',font=font(20,'segoeuib'),anchor='ra',fill='#94512f')
    for i,(phase,title) in enumerate([('phase2b3b','2B.3B    /    Furnished café'),('phase2b3c','2B.3C    /    Espresso service')]):
        x=32+i*992
        p=ROOT/'artifacts'/phase/'cycles-A-1920x1080.png'
        info=json.loads((p.parent/'final.json').read_text('utf8'))
        assert digest(p)==info['views']['A']['sha256']
        shot=Image.open(p).convert('RGB')
        assert shot.size==(w,h)
        im.paste(shot.resize((960,540),Image.Resampling.LANCZOS),(x,88))
        d.text((x,642),title,font=font(26,'segoeuib'),fill='#163f36')
        im.paste(shot.crop((0,451,480,702)).resize((480,251)),(x,692))
        d.text((x+510,732),'West counter',font=font(32),fill='#163f36')
        d.text((x+510,793),'Full-size detail',font=font(24,'segoeui'),fill='#47605b')
        d.text((x+510,849),'x 0–479     y 451–701',font=font(21,'segoeui'),fill='#47605b')
        records[phase]=dict(path=p.relative_to(ROOT).as_posix(),sha256=digest(p))
    path=folder/'comparison-A.png'
    with path.open('xb') as stream:im.save(stream,'PNG')
    with (folder/'comparison.json').open('x',encoding='utf8') as stream:
        json.dump(dict(sources=records,plate=digest(path),detailPixels=[0,451,480,702]),stream,indent=2)
        stream.write('\n')
if __name__=='__main__':compare(Path(sys.argv[1]) if len(sys.argv)>1 else OUT)
