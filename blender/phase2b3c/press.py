"""Original flat artwork. Rasterize locally, never distribute font files."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os, sys

dst=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source-assets/phase2b3c'
dst.mkdir(parents=True,exist_ok=True)
fonts=Path(os.environ['WINDIR'])/'Fonts'
cream='#f3e5c8'; pine='#17342f'; gold='#bd8949'; ink='#2a221e'
def font(size,face='georgia'):
    return ImageFont.truetype(str(fonts/(face+'.ttf')),size)
def text(x,y,line,size,colour,face='georgia',anchor='mm'):
    d.text((x,y),line,fill=colour,font=font(size,face),anchor=anchor)
def page(name,w,h,bg):
    global im,d,path
    path=dst/(name+'.png')
    if path.exists():raise FileExistsError(path)
    im=Image.new('RGB',(w,h),bg)
    d=ImageDraw.Draw(im)
def finish():
    with path.open('xb') as stream:im.save(stream,'PNG',optimize=True)
def mark(x,y,r,col):
    # Six strokes of a winter star above a folded page.
    for u,v in [(1,0),(.5,.866),(-.5,.866)]:
        d.line((x-u*r,y-v*r,x+u*r,y+v*r),fill=col,width=max(2,int(r*.065)))
    d.line((x-r,y+r*.66,x,y+r*1.08,x+r,y+r*.66),fill=col,width=max(2,int(r*.085)))
for key in ('bar','steam'):
    if (dst/(key+'.png')).exists():continue
    page(key,432,432,'#f5e9cc')
    text(216,121,'VAPEUR' if key=='steam' else 'POMPE',35,ink,'segoeui')
    text(216,307,'bar',47,ink)
    for x,digit in [(54,'0'),(378,'2' if key=='steam' else '12')]:
        text(x,255,digit,42,ink)
    finish()
if '--dials' in sys.argv:sys.exit()
page('carte',1200,1620,pine)
for i in (41,54):d.rectangle((i,i,1200-i,1620-i),outline=gold,width=3)
mark(600,181,67,gold)
text(600,365,'L’hiver',184,cream)
text(600,519,'C A F É   E T   L I B R A I R I E',42,gold,'segoeui')
for i,(a,b) in enumerate([('Espresso','3,00'),('Café crème','4,20'),('Chocolat chaud','5,00'),('Thé de Noël','4,50'),('Croissant au beurre','2,80'),('Pain au chocolat','3,20')]):
    y=715+i*109+(65 if i>3 else 0)
    text(132,y,a,69,cream,anchor='lm')
    text(1068,y,b,63,cream,anchor='rm')
for y in (615,1107,1460):d.line((132,y,1068,y),fill=gold,width=3)
finish()
for i,(region,notes) in enumerate([('Éthiopie','A B R I C O T   /   T H É'),('Guatemala','C A C A O   /   M I E L')]):
    page('origin'+str(i),600,700,cream)
    d.rectangle((17,17,583,683),outline=gold,width=4)
    mark(300,104,51,pine)
    text(300,228,'L’hiver',113,pine)
    text(300,331,'T O R R É F A C T I O N',30,ink,'segoeui')
    d.line((93,400,507,400),fill=gold,width=3)
    text(300,471,region,67,pine)
    text(300,556,notes,28,ink,'segoeui')
    text(300,625,'250 g',29,ink)
    finish()
page('plaque',1600,288,pine)
text(800,137,'C A F É    &    L I B R A I R I E',94,cream)
for x in (134,1466):mark(x,131,58,gold)
finish()
for j,title in enumerate(['CROISSANT','PAIN AU CHOCOLAT','OPÉRA','TARTE AUX FRUITS']):
    page('card'+str(j),600,168,cream)
    d.rectangle((7,7,593,161),outline=gold,width=3)
    text(300,80,title,43 if len(title)<12 else 37,ink)
    finish()
