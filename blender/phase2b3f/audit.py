"""Rebuild the illustrated review from measured evidence, then proof every page."""
from pathlib import Path
from io import BytesIO
import hashlib, json, sys, os
from xml.sax.saxutils import escape
from PIL import Image
import pypdfium2 as pdf
from reportlab.lib.colors import HexColor as color,white
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
R=Path(__file__).resolve().parents[2]
E=R/'artifacts/phase2b3f'
T=Path(sys.argv[1]).resolve()
T.mkdir(exist_ok=False,parents=True)
dest=T/'Winter-Cafe-Technical-Audit-Phase-2B.3F.pdf'
def read(key):
    return json.loads((E/key).read_text(encoding='utf8'))
summary=json.loads((Path(sys.argv[2]) if len(sys.argv)>2 else R/dest.with_suffix('.json').name).read_text(encoding='utf8'))
g=summary['series']['primary']['groups']
def m(key,view='D'):return g[key+'-'+view]
def delta(left,right,k,view='D'):return m(right,view)[k]-m(left,view)[k]
def f(a,n=2):return f'{a:,.{n}f}'
def signed(a):return f'{a:+.2f}'.replace('-','−')
def pct(a):return f'{100*a:.1f}%'
def integer(a):return f'{round(a):,}'
a,b,cold=m('A'),m('B'),summary['boot']['groups']
def st(k,scenario='fresh'):return cold[k+'-'+scenario]
def sec(ms): return f(ms/1000)+' s'
def mib(n):return f(n/1048576)
def span(group,k):
    lo,hi=group[k+'Range']
    return f(lo/1000)+'–'+f(hi/1000)
def title(k):return dict(A='3E live',B='Balanced',C='Automatic',D='30 FPS',E='24 FPS',H='High',U='Ultra',L='Low')[k]
renders={k+v:dict(filename='visual/'+k+'-'+v+'.png')
    for v in 'A D F Walk Cloth Table Detail Foot UI'.split() for k in 'ABCLHUDE'}
renders.update({s:dict(filename='sequence/'+s+'.png') for s in ['arrival','poster','lighting','entry','compact','finished','first','final']})
life=summary['efficiency']
vis=summary['visual']
host=summary['machine']
tr=summary['trace']
fonts=Path(os.environ.get('WINDIR',''))/'Fonts'
sans,bold,serif='Helvetica','Helvetica-Bold','Times-Roman'
if all((fonts/f).is_file() for f in ('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
    sans,bold,serif='Segoe','SegoeBold','Georgia'
    for label,fontfile in zip((sans,bold,serif),('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
        pdfmetrics.registerFont(TTFont(label,str(fonts/fontfile)))
pine='#173f37';body='#203832';grey='#47605b';ochre='#93532b'
X=41;W=530;H=792
c=Canvas(str(dest),pagesize=(612,H),pageCompression=1,invariant=1)
c.setTitle('Winter Café / Phase 2B.3F / Progressive loading and runtime efficiency')
c.setAuthor('Winter Café')
def rule(y,x=X,w=W,ink='#93aaa2'):
    c.setStrokeColor(color(ink));c.setLineWidth(.6);c.line(x,H-y,x+w,H-y)
def face(t,y,size=9,font=bold,col=pine,x=X,right=False):
    length=pdfmetrics.stringWidth(t,font,size)
    assert x-length>=X-2 if right else x+length<=X+W+2,(t,length)
    c.setFillColor(color(col));c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,H-y,t)
def style(font,size,leading,col):
    return ParagraphStyle('review',fontName=font,fontSize=size,leading=leading,textColor=color(col))
def text_block(t,st,width,available):
    # Reflow a short final line without shrinking type or moving the next block.
    p=Paragraph(t,st)
    _,h=p.wrap(width,available)
    if p.blPara.kind==0 and len(p.blPara.lines)>1 and p.blPara.lines[-1][0]>.80*width:
        for fraction in (.96,.92,.88,.84):
            candidate=Paragraph(t,st)
            w=width*fraction
            _,height=candidate.wrap(w,available)
            if height>h:break
            p=candidate
            if w-p.blPara.lines[-1][0]>=.24*width:break
    return p,h


def para(t,y,x=X,width=W,mode='body'):
    st={'body':(sans,11.25,15.8,body),'small':(sans,9.35,13.1,grey),'lead':(serif,14.1,19.55,grey)}[mode]
    p,h=text_block(t,style(*st),width,740-y)
    assert y+h<=742,(t,y+h)
    p.drawOn(c,x,H-y-h)
    return y+h
def heading(t,y,x=X):
    face(t,y+12,12.3,bold,pine,x)
    return y+21
def page(i,rubric,title,intro):
    print('Reviewing page',i,flush=True)
    if i>1:c.showPage()
    c.setPageSize((612,H))
    face('L’HIVER    /    WINTER BOOKSHOP CAFÉ',35,8.9)
    face('PHASE 2B.3F AUDIT     /     31 DEC 2026',35,8.9,x=571,right=True)
    rule(48)
    face(f'{i:02d}    /    '+rubric.upper(),73,9,bold,ochre)
    face(title,108,28.5,serif)
    rule(752)
    face('AMBIENCE GENERATOR    /    TECHNICAL REVIEW',770,8.7)
    face(f'{i:02d}    /    24',770,8.7,x=571,right=True)
    return para(intro,122,mode='lead')+15
def picture(key,y,x=X,width=W,height=None,crop=None):
    p=(E/renders[key]['filename'] if key in renders else E/key)
    with Image.open(p) as im:
        if crop:
            l,t,r,b=crop
            assert 0<=l<r<=im.width and 0<=t<b<=im.height,(key,crop,im.size)
            im=im.crop(crop)
        width0,height0=im.size
        if height is None:height=width*height0/width0
        assert X<=x and x+width<=X+W+.01 and 122<=y and y+height<=742,(key,x,y,width,height)
        sc=max(width/width0,height/height0)
        c.saveState()
        path=c.beginPath();path.rect(x,H-y-height,width,height);c.clipPath(path,stroke=0)
        rgb=im.convert('RGB')
        stream=BytesIO()
        rgb.save(stream,'JPEG',quality=95,subsampling=0);stream.seek(0)
        c.drawImage(ImageReader(stream),x+(width-sc*width0)/2,H-y-(height+sc*height0)/2,sc*width0,sc*height0)
        c.restoreState()
    return y+height
def cap(t,y,x=X,width=W):return para(t,y+6,x,width,'small')+15
def highlight(t,y):
    p,h=text_block(t,style(sans,10.8,15.3,body),W-29,100)
    assert y+h+20<=745,(y,h)
    for w,col in ((W,'#f7eee0'),(3,'#aa6731')):
        c.setFillColor(color(col));c.rect(X,H-y-h-20,w,h+20,fill=1,stroke=0)
    p.drawOn(c,X+15,H-y-h-9)
    return y+h+34
def table(rows,widths,y):
    formatted=[]
    assert abs(sum(widths)-W)<.01,widths
    for i,row in enumerate(rows):
        formatted.append([Paragraph(escape(str(entry)),style(bold if i*j==0 else sans,10.2,13.3,'#ffffff' if i==0 else body)) for j,entry in enumerate(row)])
    t=Table(formatted,colWidths=widths,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),color('#1b5148')),
       ('ROWBACKGROUNDS',(0,1),(-1,-1),[white,color('#f0f5f2')]),
       ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
       ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
       ('LINEBELOW',(0,0),(-1,-1),.5,color('#ccdad5'))]))
    _,h=t.wrap(W,740-y)
    assert y+h<742,(y,h)
    t.drawOn(c,X,H-y-h)
    return y+h+16


def pair(l,r,lc,rc,y,h=161,crop=None):
    # Preserve the full 16:10 view, including the DOM controls at the edges.
    w=min(258,h*1.6) if crop is None else 258
    x=X+258-w
    picture(l,y,x,w,h,crop)
    picture(r,y,X+272,w,h,crop)
    return max(cap(lc,y+h,x,w),cap(rc,y+h,X+272,w))


def figure(key,y,caption,width=W):
    # A caption shares both edges with its image, even for inset figures.
    left=X+(W-width)/2
    return cap(caption,picture(key,y,left,width),left,width)




def bars(rows,y,scale=None,marker=None):
    hi=scale or max(max(r[1] for r in rows),.001)
    for name,number,label,alt in rows:
        face(name,y+12,9.7,sans,x=X)
        assert 0<=number<=hi,(name,number,hi)
        c.setFillColor(color('#e6eeeb')); c.rect(192,H-y-14,298,10,fill=1,stroke=0)
        c.setFillColor(color('#af6a38' if alt else '#236054'))
        c.rect(192,H-y-14,298*number/hi,10,fill=1,stroke=0)
        if marker:
            c.setStrokeColor(color(pine))
            x=192+298*marker/hi
            c.line(x,H-y-17,x,H-y-1)
        face(label,y+12,9.65,bold,x=570,right=True)
        y+=20
    return y+9

def plot(points,key,y,unit,lo,hi):
    x0,x1=X+49,X+W-12
    ht=84
    for val in [lo,(lo+hi)/2,hi]:
        yp=y+ht-(val-lo)*ht/(hi-lo)
        rule(yp,x0,x1-x0,'#d0ddd6')
        face(f(val,1),yp+3,9,sans,grey,x0-10,True)
    pos=lambda i: x0+i*(x1-x0)/(len(points)-1)
    line=c.beginPath()
    for i,row in enumerate(points):
        xx=pos(i); yy=H-y-ht+(row[key]-lo)*ht/(hi-lo)
        (line.lineTo if i else line.moveTo)(xx,yy)
        c.setFillColor(color(pine));c.circle(xx,yy,1.9,stroke=0,fill=1)
    c.setStrokeColor(color(pine));c.setLineWidth(1.3);c.drawPath(line)
    for i in [1,5,10,15,20,25,30]:
        face(str(i),y+ht+15,9,sans,grey,pos(i-1)-4)
    face(unit,y+ht+15,8.7,bold,grey,X)
    return y+ht+30

def paired(k,v):return summary['series'][k]['groups'][v+'-D']
def control(k):
    return [(title(i),st(i)[k],sec(st(i)[k]),i=='A') for i in 'AB']
def comparison(q):
    return f(vis['modes']['B']['views'][q]['mean'],3)


y=page(1,'Executive summary','A faster way into the bookshop',
    'The visitor sees the entrance early, walks into a complete room and can choose how often the fire is drawn while seated.')
y=figure('BD',y,'PROGRESSIVE BALANCED    /    Camera D, 1440 × 900. Direct browser capture after the five detailed maps arrived.',445)
y=para(f"First entry needs {mib(st('B')['essential'])} MiB. In a fresh process the room was ready in {sec(st('B')['entry'])} and reached its final texture quality in {sec(st('B')['finish'])}. The previous scene finished in {sec(st('A')['finish'])}.",y)
y=table([['Live room','Seat FPS','Walk FPS','Seat GPU','Seat p99']]+[
    [title(k),f(m(k)['fps']),f(m(k,'Walk')['fps']),f(m(k)['gpu'])+' ms',f(m(k)['p99'])+' ms'] for k in 'AB'],[121,94,99,107,109],y+12)
highlight('CONDITIONALLY APPROVE    /    Retain the opt-in path. Qualify the second computer and investigate the recurring half-second gaps before expanding the room.',y)

y=page(2,'Baseline and method','One room, five configurations',
    'All tests use the same entrance, walking route, seats and fireplace. The live 3E setting remains available for direct comparison.')
y=pair('AA','AF','3E   /   Entrance A, unaltered field of view.','3E   /   Diagonal view from seat F.',y)
y=table([['Code','Appearance and delivery','Seated','Walking'],
    ['A','3E live, existing startup','60 FPS','60 FPS'],
    ['B','Progressive, fixed Balanced','60 FPS','60 FPS'],
    ['C','Progressive, Automatic','60 FPS','60 FPS'],
    ['D','Balanced, seated efficiency','30 FPS','60 FPS'],
    ['E','Balanced, seated efficiency','24 FPS','60 FPS']],[57,265,98,110],y)
y=para('Three rotations of eight one-minute trials cover Camera D in every configuration and the shared walking paths in A, B and C. Each trial warms up for about three seconds. The second rotation walks first. Deliberate slow rates apply only after sitting.',y)
y=para('The machine used an Intel Core Ultra 9 185H, Intel Arc integrated graphics and Chromium '+host['browser']+' under ANGLE D3D11 on AC. A private desktop kept the hardware browser invisible. The primary viewport was 1440 × 900 at DPR 1.',y+10)
cap('The earlier 3E report recorded 59.96 FPS seated, 12.53 ms median GPU and 28.46 s to a detailed first view. The tables here use new measurements. Mode letters are local to this audit.',y)

y=page(3,'Startup measurements','What the visitor waits for',
    'The old route lets a visitor move while the room is changing. The new route holds entry until the furniture, shadows and floor are present.')
for name,key in [('First visible content','fcp'),('Complete room ready for entry','entry'),('Full visual detail','finish')]:
    y=heading(name+'   /   fresh process',y)
    y=bars(control(key),y,30000)
y=table([['Navigation','First 3D','Ready room','Full detail','Detail range']]+[
    [title(k)+' / '+label,sec(st(k,p)['first']),sec(st(k,p)['entry']),sec(st(k,p)['finish']),span(st(k,p),'finish')]
    for p,label in [('fresh','fresh'),('context','context')] for k in 'AB'],[141,78,98,88,125],y+4)
y=para('Each scale spans 0–30 seconds. Medians and ranges cover three navigations per row. A fresh context runs in the same process with a separate HTTP cache. Timing begins at document navigation. Browser launch time is outside these values.',y,mode='small')
highlight(f"The previous first 3D draw at {sec(st('A')['first'])} showed interim furnishings. The complete-room comparison uses its first finished frame. The progressive button opens at {sec(st('B')['entry'])}.",y+14)

y=page(4,'Critical path','Where the seconds went',
    'The largest delay in the old build coincided with waiting for linked programs. Asset downloads alone cannot explain the pause.')
y=table([['Fresh process','3E live','Progressive','Interpretation']]+[
    [label,fmt(st('A')[key]),fmt(st('B')[key]),notes] for label,key,fmt,notes in [
    ('HTML response','html',sec,'Start of response'),
    ('Module entry','module',sec,'After imports ran'),
    ('WebGL context','context',sec,'Inside renderer setup'),
    ('Room build','architecture',sec,'Geometry and materials'),
    ('Reflection probe','reflection',sec,'Generated on the device'),
    ('Linked programs','linked',integer,'Observed link calls'),
    ('Program log waits','statusMs',sec,'Sum of CPU call durations'),
    ('Upload calls','uploadCalls',sec,'CPU time in selected calls'),
    ('First submission','firstSubmit',sec,'Includes first shadows')]], [143,84,96,207],y)
y=heading('One assembled room reduces the number of shader variants',y)
y=para(f"The old path drew the procedural room, then fitted the fireplace, then applied local materials. The new build prepares one assembled set. Its asynchronous shader stage took {sec(st('B')['programs'])}. Only visible candidates and nonempty draws enter preparation.",y)
y=para('A program log request can wait on earlier GPU or driver work. The total includes those waits and overlaps other stages. Upload call time measures CPU submission. Separate hardware completion and shadow timings remain unknown.',y+10)
highlight('The startup probe wraps WebGL calls. The live renderer uses parallel shader preparation when supported and keeps readbacks and forced synchronization out of the ordinary frame loop.',y+13)

y=page(5,'Progressive delivery','What has to arrive together',
    'The table, chairs and inset lamp are already in position on the first live frame. Texture density can improve independently.')
y=table([['Group','Dependency','Ready when'],['0   Entrance','HTML and styles','The name, controls and Camera A image are visible.'],
    ['1   Room','Renderer and builder','Architecture, camera, collision and seating agree.'],
    ['2   Fireside','Room and approved inputs','Both chairs, bays, hearth, table and lighting share a complete draw.'],
    ['3   Finishes','Safe entry','Five higher-density surfaces have resolved or retained a usable alternative.'],
    ['4   Future zones','Explicit per-zone rules','No unfinished assets are requested.']],[114,157,259],y)
y=heading('Ownership follows the lifetime of the world',y)
y=para('Four concurrent jobs share a priority queue. A waiting dependency occupies no slot. A stable URL identifies an immutable source. The library caches model and sampler promises and removes failed keys. Closing the world aborts transport and releases GPU resources.',y)
y=para('The chairs share geometry and local surface maps. Each retains its own placement lighting. Roughness and metalness move together. A new image uploads once before every matching material slot switches. The compact image can then be retired.',y+12)
highlight('For the next zone, register dependencies and support tests first. Keep the lighter and detailed materials compatible so a texture upgrade never changes geometry or shader inputs.',y+14)

y=page(6,'Loading sequence','Through the entrance',
    'A separate 10 Mbps pass captured these states. The button describes actual work. There is no simulated percentage or minimum wait.')
y=pair('arrival','poster','01   /   Earliest captured shell.','02   /   Camera A poster under the live interface.',y,147)
y=pair('lighting','entry','03   /   Preparing the light behind the poster.','04   /   The door opens after the first shaded draw.',y,147)
y=pair('compact','finished','05   /   Compact surfaces, input enabled.','06   /   High-density surfaces in place.',y,147)
cap('The tables stay aligned through the fade. Look for the change in the parquet grain.',y-9)


y=page(7,'Transfer budget','What crosses the network',
    'Most of the early budget buys the original limestone fireplace. The five surface upgrades and their decoder wait until entry.')
y=heading('Encoded bodies   /   MiB, local uncached navigation',y)
A0,B0=st('A'),st('B')
for k in 'AB':
    item=st(k)
    face(title(k),y+12,10,bold)
    x=145
    for key,ink in [('essential',pine),('deferred','#af6a38')]:
        value=item[key]/1048576
        if not value: continue
        w=value*25
        c.setFillColor(color(ink));c.rect(x,H-y-21,w,23,fill=1,stroke=0)
        face(f(value),y+13,10,bold,'#ffffff',x+10)
        x+=w
    face(mib(item['body']),y+13,10,bold,pine,569,True)
    y+=31
y=para('Green covers requests begun before the complete room is available. Copper marks later finishes. The figure on the right is total payload. Browser transfer counters also include protocol overhead.',y,mode='small')
files=next(i['files'] for i in summary['boot']['trials'] if i['v']=='B' and i['scenario']=='fresh')
def bundle(pattern):
    return sum(r['body'] for r in files if pattern(r['path']))
y=table([['Delivery','Payload','MiB'],
    ['Entry','Fireplace binary, including embedded materials',mib(bundle(lambda p:p.endswith('fireplace-v1.glb')))],
    ['Entry','Chairs, shelves and east bay geometry',mib(bundle(lambda p:p.endswith(('pair.glb','east.glb'))))],
    ['Entry','Entrance and five smaller WebP surfaces',mib(bundle(lambda p:'phase2b3f' in p))],
    ['Entry','Lightmaps, contact masks, floor, veneer, emission',mib(bundle(lambda p:p.endswith(('.png','.webp')) and 'phase2b3f' not in p))],
    ['Entry','HTML, modules, CSS and icon',mib(bundle(lambda p:'basis_' not in p and not p.endswith(('.png','.webp','.ktx2','.glb'))))],
    ['After','Basis JavaScript and WebAssembly',mib(bundle(lambda p:'basis_' in p))],
    ['After','Five block-compressed KTX2 textures',mib(bundle(lambda p:p.endswith('.ktx2')))]],[88,370,72],y+14)
y=para(f"Entry shifts {mib(A0['body']-B0['essential'])} MiB off the critical path. The poster and small surfaces increase the full transfer by {mib(B0['body']-A0['body'])} MiB. At full quality the scene still holds about {mib(b['resident'])} MiB of estimated texture data.",y)
y=para(f"After entry, Basis initialization took {f(B0['basis'],1)} ms in the local fresh process and {f(st('B','10')['basis'],1)} ms on the 10 Mbps link. These intervals include the decoder request. Plate decoding and the staggered uploads follow.",y+10)
cap('The residency estimate deduplicates shared image and sampler states and includes mipmaps. Driver allocations, temporary promotion overlap and render targets are outside it.',y)

y=page(8,'Network sensitivity','Early entry on slower links',
    'Slower connections widen the interval between being able to walk and seeing the full weave. Each profile uses the production build.')
y=table([['Profile','3E full','Poster¹','Ready','Full','Ready range']]+[
    [label,sec(st('A',p)['finish']),sec(st('B',p)['poster']),sec(st('B',p)['entry']),sec(st('B',p)['finish']),span(st('B',p),'entry')]
    for p,label in [('fresh','New process'),('context','New context'),('cold','Cache cleared'),('warm','Cache warm'),('50','50 Mbps'),('10','10 Mbps')]],
    [112,74,74,76,76,118],y)
y=para('¹ Poster load followed by a frame callback. Physical display can be later. The last four columns refer to Progressive. Ranges cover three trials in seconds. HTTP cache clearing affects only the isolated test profile.',y,mode='small')
y=heading('Complete room availability   /   seconds from navigation',y+16)
y=bars([(title(i)+'   /   '+p+' Mbps',st(i,p)['entry'],sec(st(i,p)['entry']),i=='A') for p in ['50','10'] for i in 'AB'],y)
y=para('DevTools imposed 40 ms latency at 50 Mbps and 85 ms at 10 Mbps, with upload throughput at one fifth of the download rate. Each shaped run used a fresh context in an existing process. The browser and operating system kept their driver caches.',y)
highlight(f"At 10 Mbps the visitor gains the finished layout {sec(st('A','10')['finish']-st('B','10')['entry'])} earlier. Full detail takes {sec(st('B','10')['finish']-st('A','10')['finish'])} longer. The previous route allowed earlier movement through changing geometry.",y+15)

y=page(9,'Automatic graphics','A stable view at a lower cost',
    'Scale the drawing buffer uniformly. Keep the text, controls and camera at the full viewport size. Let visitors impose a ceiling.')
y=table([['Choice','Pixel ceiling','Key shadow','Snow','Adjustment'],
    ['Low','921,600','512 × 512','700','Fixed'],
    ['Balanced','1,296,000','1024 × 1024','1,800','Fixed'],
    ['High','2,073,600','2048 × 2048','1,800','Fixed'],
    ['Ultra','3,686,400','2048 × 2048','1,800','Fixed'],
    ['Automatic','User limit','1024 × 1024','1,800','Measured']],[105,112,114,74,125],y)
y=heading('When to reduce detail',y)
y=para('Start at Balanced or lower. Ignore loading, transitions, hidden time, pauses and intervals longer than 90 ms. Each eligible three-second window needs at least 45 draws. More than 10% of frames above 21 ms or median GPU time above 15.2 ms counts as a slow window. Lower by one step after two such windows, four while seated.',y)
y=heading('When to recover',y+17)
y=para('A recovery window needs fewer than 2% misses and median GPU below 9.6 ms. Require seven in a row, twelve at a seat. Hold a change for nine seconds, eighteen seated. After a drop, recovery waits at least a minute. Without GPU readings the controller can only recover toward its initial ceiling.',y)
y=para('Manual selection fixes the budget. The minimum automatic budget is 518,400 pixels. Lower seated rates keep the scale steady. Deliberately slow delivery never counts as a missed 60 FPS target.',y+12)
highlight('One scale factor covers both axes. The device ratio is capped at two. No preset supersamples a DPR 1 display. Automatic changes pixels without compiling new shadow variants.',y+14)

y=page(10,'Visual comparison','The room from three distances',
    'Left, the previous live setting. Right, Progressive Balanced after delivery. These are matched browser frames with motion held still.')
for v,desc in [('A','Entrance'),('F','Diagonal'),('Walk','Approach')]:
    y=pair('A'+v,'B'+v,'3E   /   '+desc,'Balanced   /   '+desc,y,144)
cap('The same view and projection matrices frame the aisle, the stair return and the foreground chair. The approach retains the warm floor reflection and cool light from the street.',y-7)

y=page(11,'Quality settings','What a pixel budget changes',
    'Camera D stays fixed. The Low frame uses fewer pixels on this display. Higher ceilings cannot add detail once the buffer reaches native resolution.')
def buffer(k):return ' × '.join(map(str,vis['modes'][k]['initial']))
for l,r in [('A','B'),('L','C'),('H','U')]:
    y=pair(l+'D',r+'D',title(l)+'   /   '+buffer(l),title(r)+'   /   '+buffer(r),y,144)
cap('At 1440 × 900 and DPR 1, High and Ultra share a buffer and directional shadow size. At DPR 2 the two buffers were 1821 × 1138 and 2428 × 1517. Low softens the spines and rug.',y-7)

y=page(12,'Surface detail','The objects within reach',
    'Same crops from the original and final surfaces. Fine lines on the cup, the title on the book and the pleats of the lamp test different kinds of detail.')
for v,desc in [('Table','Coffee and gilt'),('Cloth','Upholstery and rug'),('Detail','Lamp and shelf')]:
    y=pair('A'+v,'B'+v,'3E   /   '+desc,'Balanced   /   Mean RGB error '+comparison(v),y,140,crop=(205,124,1235,753))
cap('Mean absolute channel difference covers each full view on a 0–255 scale. The shelf images matched pixel for pixel. The brass bands retain their silhouette with fewer segments.',y-7)


y=page(13,'Resolution scaling','The cost of a larger window',
    'At 1080p, Balanced recovers 60 FPS by shading a smaller image. Automatic held its starting budget throughout these runs.')
def bysize(tag,k):return summary['series'][tag]['groups'][k+'-D']
sizes=[('720','720p','AB'),('primary','900p','AB'),('1080','1080p','ABC'),('1440','1440p','BU')]
rows=[(label,k,bysize(tag,k)) for tag,label,keys in sizes for k in keys]
y=table([['Window','Mode','Final buffer','FPS','p99 ms','GPU ms']]+[
    [label,title(k),', '.join(r['buffers']),f(r['fps']),f(r['p99']),f(r['gpu'])] for label,k,r in rows],
    [83,101,133,69,72,72],y)
y=heading('Seat GPU time   /   ms per frame, rule at 13 ms',y)
y=bars([(label+'  /  '+title(k),r['gpu'],f(r['gpu']),k=='A' or k=='U') for label,k,r in rows],y,
       max(15,max(row[2]['gpu'] for row in rows)*1.04),13)
cap('1440 × 900 uses three one-minute trials. Other windows use two short trials each, 10 s at 720p and 1440p, 12 s at 1080p. These checks can expose a pixel bottleneck. They cannot establish long-term thermal behaviour.',y-3)

y=page(14,'Hardware performance','The cost of staying at the hearth',
    'Each primary result uses three one-minute trials. At this seat, the room remains close to the 13 ms GPU target with little margin to add more detail.')
views=[(k,v) for k in 'ABCDE' for v in (['D','Walk'] if k in 'ABC' else ['D'])]
def label(k,v):
    return title(k)+('  /  seat' if v=='D' else '  /  walk')
y=table([['Configuration','FPS','Mid','p95','p99','CPU','GPU']]+[
    [label(k,v)]+[f(m(k,v)[q]) for q in ['fps','median','p95','p99','cpu','gpu']] for k,v in views],
    [134,66,66,66,66,66,66],y)
y=para('Times in milliseconds. FPS uses total observed intervals over measured time. Mid, p95, p99 and processor columns give the median of three trial statistics. CPU is wall time through submission. GPU uses asynchronous elapsed queries.',y,mode='small')
y=heading('The geometry change',y+18)
y=para(f"The brass batch drops from 13,328 to 9,488 triangles. Smaller bands use 32, 40 or 56 segments. Large tabletop arcs retain 72. The spectacles retain their original rims. The seated draw still needs {integer(b['draws'])} calls and now shows {integer(b['triangles'])} triangles.",y)
y=para(f"The fixed seat changes by {signed(b['gpu']-a['gpu'])} ms GPU and the walk by {signed(m('B','Walk')['gpu']-m('A','Walk')['gpu'])} ms. The small reduction in triangles has no clear independent timing benefit. The new seat exceeds the provisional GPU target.",y+10)
highlight('The new path saves startup work and makes lower seated rates available. At 60 FPS the fully detailed room still asks much the same of the GPU.',y+13)

y=page(15,'Frame pacing','What the average leaves out',
    'The 20 ms target applies to interactive delivery. A 30 FPS seat deliberately allows 33.33 ms between draws. A 24 FPS seat allows 41.67 ms.')
y=heading('60 FPS paths   /   median trial p99 in ms, rule at 20',y)
y=bars([(label(k,v),m(k,v)['p99'],f(m(k,v)['p99']),v=='Walk') for k,v in views[:6]],y,24,20)
y=table([['Path','Peak p99','Over 20','Over 33.3','Over 80','Worst']]+[
    [label(k,v),f(m(k,v)['worstP99']),integer(m(k,v)['over20']),integer(m(k,v)['over33']),integer(m(k,v)['over80']),f(m(k,v)['worst'],1)]
    for k,v in views],[131,80,73,91,78,77],y+4)
y=para('Counts include every interval across three trials. Peak p99 is the highest individual trial value in milliseconds. A full 24 FPS run naturally places nearly every sample above 33.3 ms.',y,mode='small')
highlight('One Automatic walk reached 20.8 ms at p99. In the fixed Balanced runs, the longest walk gap was 54.1 ms. Neither result rules out an occasional longer interruption.',y+12)

y=page(16,'Seated efficiency','Fewer submissions per second',
    'The simulation advances in elapsed seconds. Standing restores interactive cadence. Reducing the seated rate is a visitor preference.')
y=pair('live/D-D.png','live/E-D.png','30 FPS   /   Fire and vapour in motion.','24 FPS   /   Same chair and full material quality.',y,140)
y=heading('Estimated GPU workload   /   elapsed query ms per second',y)
work=[('B','Walk'),('B','D'),('D','D'),('E','D')]
y=bars([(label(k,v),m(k,v)['gpuMsPerSecond'],f(m(k,v)['gpuMsPerSecond'],1),v=='Walk') for k,v in work],y,1000)
y=table([['Setting','Frames/s','GPU/frame','Main duty','GPU work saved']]+[
    [label(k,v),f(m(k,v)['fps']),f(m(k,v)['gpu'])+' ms',f(m(k,v)['mainDutyPct'],1)+'%',
      pct(1-m(k,v)['gpuMsPerSecond']/b['gpuMsPerSecond']) if k!='B' else '—'] for k,v in work],[130,83,100,88,129],y+3)
y=para('GPU work multiplies mean query duration by submissions per second for each trial. The table compares medians against the 60 FPS seat. Main duty divides the browser main thread’s task time by elapsed time, including warm-up and observation.',y,mode='small')
highlight('GPU duration per draw holds near 13 ms. The saving comes from drawing less often. No electrical power, battery life or temperature measurements were available.',y+14)

y=page(17,'Long session','Half an hour in one chair',
    'Thirty consecutive one-minute samples followed the live 30 FPS seat. The room stayed loaded for the entire test.')
points=life['points']
for point in points:point['heap']=point['usedSize']/1048576
y=heading('JavaScript heap   /   MiB by minute',y)
y=plot(points,'heap',y+8,'MIN',8,20)
y=heading('Longest delivered interval   /   ms by minute',y+4)
y=plot(points,'max',y+8,'MIN',0,600)
y=table([['Sample','Textures','Geometry','Requests','DOM','Listeners']]+[
    [str(n)+' min']+[integer(points[n-1][k]) for k in ('textures','geometries','requests','nodes','jsEventListeners')] for n in [1,15,30]],
    [86,87,98,96,71,92],y+4)
y=para('The mean of the minute rates was 29.98 FPS. Heap use ranged from 9.73 to 17.75 MiB and ended at 13.15 MiB. The fixed inventory provides evidence of stability over this session. It cannot exclude slower leaks.',y)
highlight('Minute two included a 541.8 ms interval. The endurance run had no performance trace, so the source of that pause remains open.',y+14)

y=page(18,'Feature costs','Where detail earns its keep',
    'Short interventions isolate one feature at a time in the same seat. Each comparison uses its two nearest control runs.')
names={'metal':'Brass and spectacles','fire sheets':'Layered fire','vapour':'Coffee steam','local response':'Local material response',
       'reflection streak':'Reflection streak','shadow lookup':'Shadow reception','filtering':'Anisotropy to one',
       'dynamic':'Fire point and shadow','transforms':'Recompute matrices','small details':'Four small batches',
       'key 512':'Key shadow at 512','key 2048':'Key shadow at 2048'}
y=table([['Intervention','Control','Changed','GPU gain','CPU gain']]+[
    [names[r['condition']],f(r['control']),f(r['gpu']),signed(r['delta']),signed(r['cpuDelta'])]
    for r in summary['cost']['B']],[186,79,84,93,88],y)
y=para('Values in milliseconds. A positive gain means less time in the changed run. Each trial lasts five seconds after warm-up. The shadow tests use the same visible frame size. Control timings drift and the interventions overlap. Their gains cannot be added.',y,mode='small')
y=para('The four small batches include brass, coffee, porcelain and the plant. The point-light test changes its shadow and shader variant too. The reflection and local response tests target the fragment shader. They are diagnostic removals only.',y+14)
highlight('Preserve the fire, cup, specular detail, local response and soft shadows. The lowest preset reduces directional shadow resolution, snow count and pixel area together.',y+14)


y=page(19,'Performance trace','Two different kinds of pause',
    'In two separate walks, the longest gap began about 119.65 seconds after the harness recorded its start. Each overlapped the same Chromium GPU query.')
y=heading('Longest intervals   /   milliseconds, Balanced walk',y)
gaps=sorted(tr['gaps'],key=lambda item:-item['ms'])
y=bars([(str(i+1)+'   /   frame '+str(item['frame']),item['ms'],f(item['ms'],1),i==0) for i,item in enumerate(gaps)],y,600)
y=table([['Gap','Prior GPU','Longest matching event','Thread']]+[
    [f(r['ms'],1)+' ms',f(r['previousGpuMs'])+' ms',desc,thread] for r,desc,thread in zip(gaps,
    ['CollectDawnInfo, 557.8 ms','GetVSyncIntervalIfAvailable, 149.5 ms','Main task, 5.6 ms'],['GPU main','GPU VSync','Renderer'])],
    [83,88,230,129],y+3)
y=heading('How much can the trace explain?',y)
y=para('The 550 ms interval overlapped a long Chromium GPU capability query. The preceding café draw used 12.57 ms GPU. The 162.6 ms gap aligned with a Windows vertical-sync interval query. No new resource requests were recorded. The shorter gap has no similarly conclusive event.',y)
y=para(f"The Balanced trace recorded {integer(tr['events'])} events with {f(abs(tr['driftMs']),3)} ms clock drift and no reported loss. Both diagnostic walks are separate from the primary series.",y+12)
auto_trace=summary['followup']['traceAuto']
worst_auto=max(auto_trace['gaps'],key=lambda event:event['ms'])
query=next(e for e in worst_auto['longest'] if 'CollectDawnInfo' in e['name'])
assert auto_trace['calibrated'] and not auto_trace['lost']
assert not auto_trace['probe']['newResources'] and not auto_trace['timing']['changes']
y=heading('A second walk with Automatic',y+15)
y=para(f"The {f(worst_auto['ms'],1)} ms pause overlapped a {f(query['ms'],1)} ms CollectDawnInfo call. The prior GPU draw took {f(worst_auto['previousGpuMs'])} ms. Neither trace showed a new download, shader link or resolution change. A separate 133.3 ms interruption remains unexplained.",y)
highlight('The 537.5 ms baseline walk, 541.8 ms endurance pause, 562.5 ms 720p walk and two quick-test gaps had no traces. Their cause remains open.',y+15)

y=page(20,'Background operation','When nobody is watching',
    'A real tab switch and a manual 3D suspension exercise different paths. Both should stop scene submissions without advancing the fire clock.')
y=table([['State','Seconds','Draws','Fire Δ','Main duty','Requests Δ']]+[
    [r['label'].capitalize(),f(r['after']['seconds']-r['before']['seconds'],1),str(r['draws']),
     f(r['after']['phase']-r['before']['phase'])+' s',f(r['mainDutyPct'],2)+'%',str(r['after']['requests']-r['before']['requests'])]
    for r in life['background']],[115,75,63,77,95,105],y)
y=para('The first automation context held the tab visible. The visibility pass therefore used Chromium’s own DevTools pipe, a private temporary profile and another real tab. The document reported hidden and then visible. A frozen-page command that left rendering active was excluded.',y)
y=heading('Twelve returns to the armchair',y+17)
cycles=life['cycles']
y=table([['Visit','Textures','Geometry','Listeners','DOM nodes','Requests']]+[
    [str(i+1),str(row['stats']['textures']),str(row['stats']['geometries']),str(row['retained']['jsEventListeners']),
     str(row['retained']['nodes']),str(row['requests'])] for i,row in enumerate(cycles) if i in [0,1,5,11]],
    [64,87,93,84,112,90],y)
y=para('The first route touched additional geometry on different visits. For the repeat, the camera looked in all four directions at each viewport. Every return had the same live mesh, material and texture identifiers. DOM counts here follow an explicit diagnostic collection.',y)
highlight('The larger renderer inventory after walking reflects additional visible surfaces. The isolated seated run never visited those views. Compare like routes before interpreting cache growth.',y+13)

y=page(21,'Verification','Failure without a broken room',
    'The entrance stays closed while the room is unsafe. A failed surface upgrade leaves the current material usable.')
y=table([['Condition','Expected and observed result'],
    ['Missing fireplace','One retry, then the existing fallback with navigation intact.'],
    ['Missing lightmap','Keep a safe group. Enter and walk with a recovery notice.'],
    ['Corrupt KTX2','Retry the affected plate as WebP.'],
    ['Unsupported format','Skip Basis and the KTX2 downloads.'],
    ['Both finishes fail','Keep the compact finish and show a retry notice.'],
    ['Delayed preparation','The button stays disabled while shader jobs are outstanding.'],
    ['Cancelled navigation','A new visit owns a new queue and complete scene.'],
    ['Lost WebGL context','Suspend, rebuild generated targets and resume on restoration.'],
    ['Bad preferences','Reject invalid values and retain valid saved fields.'],
    ['Closing twice','Release the shared GPU resources once.']],[167,363],y)
y=para('The regression suite covers both stair directions, the six camera records, collision landmarks, sitting, suspension and standing. The placement replay checks the lamp, cup, book, spectacles, fuel and their supports.',y)
highlight('The lamp base and shelf top still coincide at 1.2545 m. The nearest books leave approximately 30 mm on both sides. The revised brass bands leave all supports in place.',y+12)

y=page(22,'Device qualification','One machine is still outstanding',
    'The verified hardware used the integrated Intel Arc adapter. The presence of a second adapter in Windows does not establish a second performance result.')
y=figure('sequence/UI-2520.png',y,'AUTOMATIC    /    2520 × 1080 window and 1738 × 745 buffer. The controls remain at viewport resolution.')
y=heading('Reproduce on the other Windows computer',y+2)
y=para('Use the independent checkout on AC with matching source, public files and a local Playwright Chromium installation. Close other GPU workloads. Run the command from the repository root. A fresh local result directory is selected for every run.',y)
y=highlight('npm.cmd run runtime:qualify -- --suite primary',y+12)
y=para('Compare qualification.json with the local trial records. Match the index and asset hashes first. Check the actual GPU, browser, power plan, display refresh, DPR, buffer and available block compression. Compare fixed settings first, then Automatic and the two lower seated rates.',y)
cap('The Intel panel reported 2560 × 1600 at 240 Hz. The primary browser viewport was emulated at DPR 1. The 60 FPS application limit remained active. See the reproduction guide for other suites.',y)

y=page(23,'Preservation and regression','What stayed intact',
    'The approved Blender references and existing runtime files remain the inputs. This release adds an entrance image and five lower-density surfaces.')
qa=summary['verification']
y=table([['Evidence','Result']]+[[row['name'],row['result']] for row in qa['checks']]+[
    ['Qualification export','Three schema tests passed. All eight launch cases record the processor and main-thread activity separately.']],[182,348],y)
y=para('The active workspace remains outside OneDrive. The protected art inventory still includes the approved r2 reference. The new browser files belong with the application. Their edition file records source and output hashes.',y)
y=para('The source revision is based on 6484efa with local changes, including prior uncommitted work. The original production directory and build inputs were copied outside the repository before rebuilding. Earlier technical evidence remains separate.',y+10)
highlight('No commit, push, deployment, asset publication or shared baseline was made. The local handoff remains blocked by uncommitted source. The second computer needs the matching revision before comparison.',y+14)

y=page(24,'Decision','Keep the room within reach',
    'The current room opens sooner and can stay on screen with substantially less sustained work. The remaining risk is the margin for additional content.')
y=figure('BWalk',y,'PROGRESSIVE BALANCED   /   Walking height at the hearth. The same fitted lamp, table, rug and chair remain in view.',416)
y=heading('What to keep',y)
y=para('Keep the gated entrance, the lighter first surfaces, explicit seated rates and a bounded pixel budget. Under Balanced the close-ups retained the book lettering, fabric, warm stone, pleated shade and supporting shelf. Low softened fine spines and the rug.',y)
y=heading('What to qualify next',y+12)
y=para('Repeat the trial on the other device. Trace fresh-process first draws and intermittent pauses. Check slower links and the short-lived image overlap. Set a per-zone budget before adding more surfaces to the café.',y)
highlight('CONDITIONALLY APPROVE    /    Keep the current default. Broader integration should wait for the hardware comparison and a decision on the limited 60 FPS GPU margin.',y+12)

c.save()
proof=pdf.PdfDocument(dest)
assert len(proof)==24
pages=[]
for i,p in enumerate(proof):
    assert tuple(p.get_size())== (612,792)
    text=p.get_textpage().get_text_bounded()
    assert 'PHASE 2B.3F AUDIT' in text and 'TECHNICAL REVIEW' in text
    pages.append(len(text))
    p.render(scale=1.3).to_pil().save(T/f'page-{i+1:02d}.png')
(T/'audit-check.json').write_text(json.dumps(dict(file=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
    pages=len(pages),textLengths=pages,dimensions='US Letter, portrait',rasterized=len(pages)),indent=2)+'\n','utf8')
print(dest,pages)
