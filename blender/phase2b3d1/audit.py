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
E=R/'artifacts/phase2b3d1'
T=Path(sys.argv[1]).resolve()
T.mkdir(exist_ok=False,parents=True)
dest=T/'Winter-Cafe-Technical-Audit-Phase-2B.3D.1.pdf'
def read(key):
    return json.loads((E/key).read_text(encoding='utf8'))
summary=json.loads((R/dest.with_suffix('.json').name).read_text(encoding='utf8'))
g=summary['groups']
def m(key,view='D'):return g[key+'-'+view]
def delta(left,right,k,view='D'):return m(right,view)[k]-m(left,view)[k]
def f(a,n=2):return f'{a:,.{n}f}'
def signed(a):return f'{a:+.2f}'.replace('-','−')
def pct(a):return f'{100*a:.1f}%'
def integer(a):return f'{round(a):,}'
a,b,u,d,h,e=[m(k) for k in 'ABCDHE']
modes={'A':'Original','B':'Surfaces','C':'Corrected','D':'Optimized','H':'Plus chair','E':'Expanded'}
renders={}
for v in summary['cameras']['views']:
    for k in 'ABCDE':
        folder='baseline' if k in 'ABC' else 'final'
        renders[k+v]=dict(filename=f'{folder}/{k}-{v}.png')
    ref='../phase2b3d' if v in ('A','D','Walk') else '.'
    renders['X'+v]=dict(filename=f'{ref}/reference/Cycles-{v}.png')
p=summary['placement']
visual=summary['visual']['samples']['Optimized']['views']
cells=summary['visual']['crops']
fonts=Path(os.environ.get('WINDIR',''))/'Fonts'
sans,bold,serif='Helvetica','Helvetica-Bold','Times-Roman'
if all((fonts/f).is_file() for f in ('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
    sans,bold,serif='Segoe','SegoeBold','Georgia'
    for label,fontfile in zip((sans,bold,serif),('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
        pdfmetrics.registerFont(TTFont(label,str(fonts/fontfile)))
pine='#173f37';body='#203832';grey='#47605b';ochre='#93532b'
X=41;W=530;H=792
c=Canvas(str(dest),pagesize=(612,H),pageCompression=1,invariant=1)
c.setTitle('Winter Café / Phase 2B.3D.1 / Resource optimization and visual validation')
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
def para(t,y,x=X,width=W,mode='body'):
    st={'body':(sans,11.25,15.8,body),'small':(sans,9.35,13.1,grey),'lead':(serif,14.1,19.55,grey)}[mode]
    p=Paragraph(t,style(*st))
    _,h=p.wrap(width,740-y)
    assert y+h<=742,(t,y+h)
    p.drawOn(c,x,H-y-h)
    return y+h
def heading(t,y,x=X):
    face(t,y+12,12.3,bold,pine,x)
    return y+21
def page(i,rubric,title,intro):
    if i>1:c.showPage()
    face('L’HIVER    /    WINTER BOOKSHOP CAFÉ',35,8.9)
    face('PHASE 2B.3D.1 AUDIT     /     31 DEC 2026',35,8.9,x=571,right=True)
    rule(48)
    face(f'{i:02d}    /    '+rubric.upper(),73,9,bold,ochre)
    face(title,108,28.5,serif)
    rule(752)
    face('AMBIENCE GENERATOR    /    TECHNICAL REVIEW',770,8.7)
    face(f'{i:02d}    /    16',770,8.7,x=571,right=True)
    return para(intro,122,mode='lead')+15
def picture(key,y,x=X,width=W,height=None,crop=None):
    p=(E/renders[key]['filename'] if key in renders else E/key)
    with Image.open(p) as im:
        if crop:im=im.crop(crop)
        width0,height0=im.size
        if height is None:height=width*height0/width0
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
    p=Paragraph(t,style(sans,10.8,15.3,body));_,h=p.wrap(W-29,100)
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
    picture(l,y,X,258,h,crop)
    picture(r,y,X+272,258,h,crop)
    return max(cap(lc,y+h,X,258),cap(rc,y+h,X+272,258))


y=page(1,'Executive summary','Sharing the fireside',
    'A second chair and a neighboring bay test how much of the café can share one set of surfaces without repeating its light or its contents.')
y=cap('Browser E   /   Camera D, 1440 × 900. Both fitted bays sit beside the original authored limestone fireplace.',picture('ED',y))
y=heading('The first pair now costs '+f(d['memory']-a['memory'])+' MiB',y)
y=para(f"Block compression, smaller emission and isolated light charts recover {f(summary['savedMiB'])} MiB, or {pct(summary['savedFraction'])} of the original increase. The second pair adds {f(e['memory']-d['memory'])} MiB. With all four pieces installed, the scene averages {f(e['fps'])} FPS seated and {f(m('E','Walk')['fps'])} walking on Intel Arc.",y)
y=highlight('Conditionally approve the shared surface workflow for small, measured groups. Keep the original browser room as the default. Long frames, first-load cost and a second physical GPU still need qualification.',y+13)

y=page(2,'Baseline and methodology','A controlled comparison',
    'The current baseline includes the shelf lamp correction. The prior 18,362-triangle result describes an earlier edition.')
y=table([['Mode','Version in the browser','What this isolates'],
    ['A','Phase 2B.2, default','Original furniture and the authored fire'],
    ['B','3D v2 geometry and PBR','Chair and 83-book bay, 18,290 triangles'],
    ['C','3D v2 plus the static bake','Corrected lamp, contact mask and UV1'],
    ['D','3D.1 optimized pair','New surface encoding and lighting'],
    ['H','D with the second chair','One marginal cost, diagnostics only'],
    ['E','H with the eastern bay','Four visible pieces and 160 books']],[58,205,267],y)
y=heading('Thirty-six minutes on line power',y)
y=para('Three one-minute trials per view and mode followed 180 warm-up frames. The sequence rotated between rounds and reversed seat and route order. Each context entered through the café, then sat at D or walked the entrance aisle between the same two turning points. The control run before editing is separate.',y)
y=para('Windows recorded a power change and standby during the first sequence. Six original runs remain in the evidence with their power labels. Six AC repeats replace only those runs. Every slow frame in the accepted series remains in the statistics.',y+10)
y=heading('Test machine',y+13)
y=para('Intel Core Ultra 9 185H and integrated Intel Arc, Chromium '+summary['machine']['browser']+' on ANGLE Direct3D 11. A private Windows desktop kept the browser invisible on the 240 Hz system. The primary runs used Balanced graphics, 1440 × 900, DPR 1 and the normal 60 FPS cap.',y)
y=para('FPS pools all frames over elapsed time. Each percentile is the median of three run percentiles. Counts are sums and peaks are maxima. The report also flags the worst individual p99. Power and display settings were left in place.',y+12,mode='small')

y=page(3,'Texture memory','Where the memory went',
    'JPEG and PNG kept the download small. Once sampled, the two largest images alone occupied 21.33 MiB including mipmaps.')
y=table([['Texture role','C size','D size','C MiB','D MiB'],
    ['Color, sRGB','2048 × 1024','2048 × 1024','10.67','2.67'],
    ['Normal, linear','2048 × 1024','2048 × 1024','10.67','2.67'],
    ['Roughness and metal','1024 × 512','1024 × 512','2.67','0.67'],
    ['Shade emission','1024 × 512','512 × 256','2.67','0.67'],
    ['Indirect and visibility','768 × 768','768 × 768','3.00','2.25'],
    ['Contact receiver','192 × 192','192 × 192','0.19','0.19'],
    ['Added to A','Six textures','Six textures',f(u['memory']-a['memory']),f(d['memory']-a['memory'])]],
    [157,107,107,80,79],y)
y=heading('Estimated storage above the original room',y)
for k,ink in zip('CDE',['#9a5932','#27594f','#41796d']):
    n=m(k)['memory']-a['memory']
    face(modes[k],y+13,10,bold)
    c.setFillColor(color('#ebf1ef'));c.rect(X+92,H-y-16,352,14,fill=1,stroke=0)
    c.setFillColor(color(ink));c.rect(X+92,H-y-16,352*n/30,14,fill=1,stroke=0)
    face(f(n)+' MiB',y+13,10,bold,ink,571,True)
    y+=26
y=para('The first group clears both the 50% reduction and the 15 MiB allowance. The second group fits just inside 5 MiB. Storage still grows with placement lighting, even when the surface texture count stays fixed.',y+5)
y=para('The texture ledger counts a shared upload once. It records resolution, encoded bytes, color space, mip levels, GPU format, image identity and material slots. The historical mesh estimate omits point sprites. The independent survey includes them. Neither measures driver overhead, render targets or process memory.',y+12,mode='small')

y=page(4,'Compression and materials','Reading the weave',
    'The palest fabric made the choice of encoder visible. Color noise and softened fibers were more objectionable than a larger download.')
# Actual 1:1 source pixels from the matched encoder test, enlarged here.
for j,(id,caption) in enumerate([(0,'UASTC   /   retained'),(1,'ETC1S   /   color noise'),(2,'Half size   /   softer fibers')]):
    x=X+180*j
    picture('options/Cloth.png',y,x,170,128,(330*id,0,330*id+330,248))
    cap(caption,y+128,x,170)
y+=166
y=heading('The uploaded formats on Intel Arc',y)
y=para('All three Basis Universal maps reached BC7 on this adapter. Color used the sRGB upload, normals and packed finish used linear blocks. Full mip chains protect the grain and fine lettering in motion. The green channel drives roughness, blue drives metalness. Alpha remains useful for the separate light atlas.',y)
y=table([['Controlled substitution','MiB including points','Observed tradeoff']]+
    [[label,f(summary['options']['samples'][key]['memory']/1048576),note] for key,label,note in [
    ('UASTC','Full UASTC','Selected for the surface maps'),
    ('T','ETC1S','Less transfer, same GPU allocation'),
    ('R','Half dimensions','Less spine and thread definition'),
    ('L','Smaller light and shade','Less contact and shade precision'),
    ('U','Full emission','Nearly identical, costs 2 MiB more'),
    ('W','WebP fallback','Widely decodable, larger in memory')]],
    [156,121,253],y+12)
y=para('Encoder tests share the first lighting pass. The final edition refines cushion shading. The loader requests WebP when no compatible block format is available or transcoding fails. A successful compressed load skips the corresponding WebP images.',y,mode='small')

y=page(5,'Resource sharing','One surface, several places',
    'A chair can move across the rug and keep its cloth, metal and geometry. It cannot take its old shadow with it.')
y=pair('ECloth','EFen','<b>Oat</b>   /   Original converted chair','<b>Fen</b>   /   Shared shell with a loden tint',y)
y=heading('A check on live object identity',y)
y=para('Four meshes resolve to three geometry buffers and three lit materials. Both chairs point to the same geometry. Every mesh binds the same color, normal, finish and parchment samplers. Each case has its own mesh. The first chair and bay share one light atlas. The other two placements each bind a different one.',y)
y=heading('Direct and indirect light',y+12)
y=para('UV0 carries the surface family. UV1 addresses a placement bake. Linear RGB replaces the local hemisphere diffuse term. Alpha attenuates diffuse environment light. Direct fire, reflections and shadow maps stay dynamic. Bilinear filtering on a single level keeps light within three-pixel gutters. The masks still mip normally.',y)
y=heading('Who releases the resources',y+12)
y=para('The world owns a URL and sampler cache. Model instances borrow geometry. The study releases clones, restores procedural batches and disposes its own materials. The world closes the shared textures and decoder. The replacement becomes visible only after all required files settle.',y)
y=para('This works for compatible UV layouts. A new fabric family or a very different book scale may still need another atlas. No per-frame validation runs in the production scene.',y+10,mode='small')

y=page(6,'Expansion and marginal cost','The next two pieces',
    'The second chair reuses a surface and a mesh. The second case reuses the surface but keeps the arrangement from the approved scene.')
y=pair('EBay','XBay','<b>E</b>   /   Eastern bay, runtime','<b>Cycles</b>   /   Approved 3C, same pose',y)
times=[summary['loading']['warmProcess'][k]['installMs'] for k in 'DHE']
y=table([['Camera D increment','First pair','Chair','East bay']]+[
    [label]+[func(delta(l,r,key)) for l,r in [('A','D'),('D','H'),('H','E')]] for label,key,func in [
        ('Net triangles','triangles',integer),('Draw calls','calls',integer),('New textures','sceneTextures',integer),
        ('Estimated texture MiB','memory',f),('Transfer MiB','transfer',lambda x:f(x,3)),
        ('Median GPU change, ms','gpu',signed)
    ]]+
    [['Install time¹, ms',f(times[0],0),signed(times[1]-times[0]),signed(times[2]-times[1])]],
    [198,112,106,114],y)
y=para('¹ Install time uses warm-process medians across both views. First pair shows total time. Neighboring columns show increments. Loading overlaps decoding and the fireplace. Small negative changes are within run variability.',y,mode='small')
y=para('Gross additions are 11,856 and 5,512 triangles. The replacements displace primitives. The east case keeps 77 authored books, the print and a celadon vase. Seventeen spines use substitute tiles. The chair shell differs by up to 4.44 mm from the second source.',y+10)

y=page(7,'Physical validation','The lamp rests on the shelf',
    'The smaller 29.5 cm lamp was already in the corrected browser edition. Its predecessor remains visible in the preserved Blender scene.')
y=pair('XDetail','EDetail','<b>3C Cycles</b>   /   Historical projecting ledge','<b>E browser</b>   /   Base supported by the board',y)
y=heading('Measured support',y)
lamp=p['lamp']
base=next(row for row in p['contacts'] if row['object'].startswith('Foot'))
y=para(f"The foot measures {f(base['gapMm'],3)} mm from the shelf within a 0.5 mm limit. The shade clears the neighboring volumes by {f(1000*lamp['leftClearance'],1)} and {f(1000*lamp['rightClearance'],1)} mm. The shelf and lamp light charts match v2 pixel for pixel. Both chair masks cover all four shoes apiece.",y)
y=heading('What would fail',y+12)
y=para('The validator replays the actual exported triangle spans. Gravity rays test corners and underside faces. Interior rays found the support beneath four overhanging books. Hulls filter pairs for triangle crossing tests. Injected faults include a 20 mm lift, a 10 mm penetration and a 75 mm sideways shade collision. Declared sockets, offsets and anchors have separate rules.',y)
y=highlight(f"{len(p['contacts'])} support checks cover books, ornament bases, lamp joints, eight feet and the tabletop assembly. {len(p['failed'])} failed contacts and {len(p['intersections'])} crossings flagged for review. Tests are limited to declared relationships. They cannot rule out every hidden intersection.",y+13)

y=page(8,'Visual comparison    /    Camera D','At the fireplace',
    'The camera and the direct firelight stay fixed. Follow the right edge of the fireplace to compare binding detail and chair profiles.')
y=pair('AD','CD','<b>A</b>   /   Phase 2B.2 browser','<b>C</b>   /   Corrected 3D browser',y)
y=pair('DD','ED','<b>D</b>   /   Resource-optimized browser','<b>E</b>   /   Expanded browser',y)
y=heading('What survived',y)
y=para(f"C to D changes the average 8-bit channel value by {f(visual['D']['mae'],3)} at the seat and {f(visual['Walk']['mae'],3)} at walking height. The room average includes unchanged pixels. Close crops show more variation, particularly in gold details. The chair silhouette, piping and shelf rhythm hold up.",y)

y=page(9,'Visual comparison    /    Detail','Close to the furniture',
    'Piping, gilded type and the dark line at each foot are more useful quality checks than an average across an unchanged room.')
y=pair('CCloth','DCloth','<b>C</b>   /   Original weave','<b>D</b>   /   UASTC, same crop',y,141,(535,355,865,535))
y=pair('CDetail','DDetail','<b>C</b>   /   Gilding and walnut','<b>D</b>   /   Same light, shared surfaces',y,133,(365,386,695,558))
y=pair('EFoot','XFoot','<b>E</b>   /   Rug contact, browser','<b>Cycles</b>   /   Same pose, approved room',y,133,(490,421,840,601))
y=para(f"Mean absolute differences in 330 × 248 crops are {f(visual['Cloth']['crop']['mae'])} for upholstery and {f(visual['Detail']['crop']['mae'])} for the bindings. Fine letters soften slightly. The browser rug and contact darkening remain simpler than the offline finish.",y,mode='small')

y=page(10,'Visual comparison    /    Distance','Across the room',
    'The change reads most clearly along the aisle. From the entrance the fireplace remains the visual anchor.')
y=pair('CWalk','EWalk','<b>C</b>   /   Aisle at eye height','<b>E</b>   /   Two fitted bays, same approach',y,145)
y=pair('AA','EA','<b>A</b>   /   Original entrance','<b>E</b>   /   Expanded entrance',y,142)
y=pair('EF','XF','<b>E</b>   /   Camera F, browser','<b>Cycles</b>   /   Camera F, approved 3C',y,142)
y=para('The browser remains lighter and flatter. The cool glazing, complex reflections and pools of light in Cycles are room-wide differences outside this conversion. The comparison viewer preserves all uncropped frames.',y,mode='small')

y=page(11,'Performance    /    Primary matrix','The cost of each frame',
    'The frame cap can hide a change in GPU cost. Read the elapsed GPU and CPU submission columns beside the interval distribution.')
perf=[['View','FPS','p50','p95','p99','Max','CPU','GPU','>20','>33.3']]
for k in modes:
    for name,view in [('Seat','D'),('Walk','Walk')]:
        row=m(k,view)
        perf.append([k+' · '+name,f(row['fps'])]+[f(row[q],1) for q in ['median','p95','p99','worst']]+
                    [f(row[q]) for q in ('cpu','gpu')]+[row['over20'],row['over33']])
y=table(perf,[73,52,45,45,45,55,50,50,50,65],y)
y=para('1440 × 900, Balanced, DPR 1. Times in milliseconds. CPU and GPU show medians. Final columns count intervals across three minutes per row. Divide by three for approximate events per minute. The adjacent JSON includes each trial and the exact rates.',y,mode='small')
y=heading('What the cap conceals',y+13)
outliers=[t for t in summary['trials'] if t['p99']>20]
y=para(f"At the seat, D changes GPU time by {signed(d['gpu']-u['gpu'])} ms against C. E changes it by {signed(e['gpu']-u['gpu'])} ms. Walking E costs {f(m('E','Walk')['gpu'])} ms on the GPU. {len(outliers)} of 36 runs exceeded the 20 ms p99 guide. The worst individual p99 was {f(max(row['p99'] for row in summary['trials']),1)} ms.",y)
y=highlight('Stable medians do not make a half-second interruption acceptable. The slowest AC runs remain in both the per-trial file and the results above.',y+12)


y=page(12,'Frame pacing    /    Trace evidence','Inside a half-second pause',
    'The browser reproduced the stall while seated in the original room. The walking controller and the new assets are unnecessary to trigger it.')
y=heading('Two clocks, one interruption',y)
# Paired intervals use the same scale. Position by actual calibrated start on the page clock.
controls=summary['trace'][-1]
event=summary['timeline'][-1]['events'][0]
gap=max(controls['gaps'],key=lambda x:x['ms'])
origin=gap['timestamp']-gap['ms']
for label,offset,duration,ink in [
    ('Application interval',0,gap['ms'],'#9a5932'),
    ('GPU thread discovery',event['pageTimeMs']-origin,event['durationMs'],'#21594c')]:
    face(label,y+13,10,bold)
    c.setFillColor(color('#ebf1ef'));c.rect(X+126,H-y-16,318,14,fill=1,stroke=0)
    c.setFillColor(color(ink));c.rect(X+126+(3+offset)*.52,H-y-16,duration*.52,14,fill=1,stroke=0)
    face(f(duration,1)+' ms',y+13,10,bold,ink,571,True)
    y+=26
y=para('Calibrated Chromium trace, stationary A, second minute. The GPU main thread entered gpu_info_collector::CollectDawnInfo about 1 ms before the start of the delayed interval. The previous frame took 3.3 ms to submit. No visible-tab change, shader compile, upload, new request or long JavaScript task explains the gap.',y+2)
y=table([['Evidence','Delay','Interpretation'],
    ['3D v1, A and B','541.6 / 541.4 ms','No synchronized trace was recorded.'],
    ['3D.1, A walk','545.7 ms','Prior GPU elapsed query reached 546.9 ms.'],
    ['AC repeat, B walk','532.8 ms','Prior GPU query was only 10.5 ms.'],
    ['C walk, warm-up','533.3 ms¹','GPU discovery occupied 544.5 ms.'],
    ['A seated, trace','591.8 ms','GPU discovery occupied 590.1 ms.']],[131,114,285],y+12)
y=para('¹ Browser callback spacing during warm-up. This event is outside the scored minute. All three traces calibrated within 0.06 ms and reported no data loss. Tracing changes timing and remains separate from the main matrix.',y,mode='small')
y=heading('What the evidence supports',y+13)
y=para('The two discovery events occurred about two minutes after browser startup. The AC stalls fall at a similar process age. This makes Chromium capability collection the leading explanation for that cluster. Individual untraced frames remain unattributed. GPU elapsed time can include scheduling delays.',y)
y=para('Shorter gaps had several signatures. A 99.8 ms walk interval included 61.8 ms in GPU paint. Another 75 ms gap included a 73 ms renderer callback. Driver waits, thermal limits and competing work remain possible. No renderer or power settings were changed to hide them.',y+10,mode='small')

y=page(13,'Loading and memory','A smaller resident footprint',
    'Compression saves device memory and adds delivery cost. The coldest trial starts a new browser before the first usable draw.')
ready=summary['loading']['warmProcess']
cold=summary['cold']
r=[['Mode','MiB¹','Wire²','Draws','Triangles','Meshes³','Maps³','Warm','Cold']]
for k in modes:
    t=m(k)
    r.append([k,f(t['memory']),f(t['transfer']),integer(t['calls']),integer(t['triangles']),t['sceneGeometries'],
        t['sceneTextures'],f(ready[k]['firstDrawMs']/1000),f(cold[k]['ready']/1000)])
y=table(r,[48,51,54,54,78,64,62,59,60],y)
y=para('¹ Estimated texture MiB.   ² Navigation and resource transfer in MiB over localhost.   ³ Unique scene geometries and material texture allocations, including off-camera content. Draws and rendered triangles describe the seat. Warm and cold columns give seconds to the first post-load draw.',y,mode='small')
y=heading('Loading on a fresh process',y+14)
y=para(f"E first drew after {f(cold['E']['ready']/1000)} seconds. The original room already took {f(cold['A']['ready']/1000)} seconds. E fetched the decoder in 529.8 KiB. Loader readiness took {f(cold['E']['loading']['decoderMs']/1000)} seconds, and total surface preparation including decoding took {f(cold['E']['loading']['surfacesMs']/1000)} seconds. These overlapping stages include scheduling and startup.",y)
y=para(f"In fresh contexts of a running process, E took {f(ready['E']['decoderMs'],0)} ms to prepare the decoder and {f(ready['E']['installMs'],0)} ms to install the group. First draw includes the room and fire. The separate cold series has one process per configuration. Driver and operating system caches may persist.",y+10)
y=highlight('Budget for transfer and residency separately. The added chair and bay cost less than one more MiB on the wire, but a new atlas family could require another 3.72 MiB before mesh or lighting data.',y+12)

y=page(14,'Resolution and endurance','Where the margin narrows',
    'Shorter trials check sensitivity to pixel count. A separate 15-minute session keeps a single expanded scene open at the primary resolution.')
def comparison(group,key,metric):
    t=[next(row for row in group if row['mode']==key and row['view']==v) for v in ('D','Walk')]
    return ' / '.join(f(i[metric],1) for i in t)
diag=summary['diagnostics']
res=[['Buffer','Mode','FPS¹','GPU ms¹','p99 ms¹']]
for label,records in [('720p',diag['1280x720']),('1080p',diag['1920x1080']),('1080p repeat',summary['secondaryObserved'])]:
    for k in ('EDC' if label.endswith('repeat') else 'CDE'):
        res.append([label,k]+[comparison(records,k,item) for item in ['fps','gpu','p99']])
y=table(res,[113,59,121,116,121],y)
y=para('¹ Seat / walk. Twelve seconds per pose. The repeat reverses the order. The first D seat had a 295.2 ms gap. A separate 30-second reverse series slowed to 21.3 FPS for D seated. Other work occupied 52–58% of the same GPU engine in three samples. All series are in the JSON. Uncapped 1440 × 900 checks reached 68.3 FPS in C and 72.8 in E.',y,mode='small')
points=summary['soak']
lo,hi=[func(row['usedSize'] for row in points)/1048576 for func in (min,max)]
y=heading('A quarter of an hour at Camera D',y+13)
y=para(f"Minute samples recorded {points[0]['textures']} textures, {points[0]['geometries']} geometries and {points[0]['requests']} requests throughout. Live JavaScript heap varied between {f(lo)} and {f(hi)} MiB. The final interval ended at {f(points[-1]['usedSize']/1048576)} MiB. V8 heap capacity grew from 12.39 to 25.14 MiB. The samples include benchmark allocations.",y)
y=para(f"The average across all intervals was 59.82 FPS. The largest gap was {f(max(row['max'] for row in points),1)} ms. Stable resource counts in one stationary scene do not rule out long-term growth during repeated interaction, browser memory retention or graphics driver leaks.",y+9,mode='small')

y=page(15,'Regression and preservation','What remains intact',
    'The application, the portable browser derivatives and the protected Blender sources have separate checks.')
checks=summary['verification']
y=table([['Coverage','Evidence'],
    ['Build and behavior',checks['application']],
    ['Failure and re-entry',checks['fallback']],
    ['Geometry','Six camera transforms and 79 collision records match. Maximum Camera D landmark error is 0.55 px.'],
    ['Comparisons','Ten 1440 × 900 poses. The 3C Cycles references match the exported cameras. Sixty additional 16:9 browser frames checked.'],
    ['Preservation',checks['preservation']],
    ['Local catalog','125 local artistic files. The 3B and 3C masters reopened with 46 and 56 packed images. All 15 new derivatives match the release ledger.']],
    [145,385],y)
y=heading('The second computer is pending',y)
y=para('Use the same source changes and release hashes in an independent checkout. Install project dependencies and Chromium, then run benchmark.py with a new local directory and the full suite. Match graphics and power. Save the adapter, refresh, runtime formats and results as a separate device series.',y)
y=para('The first machine used a 240 Hz panel and a 60 FPS cap. The WebP fallback misses the memory goal. A second device must demonstrate acceptable quality, pacing and startup using its actual transcode format.',y+10)
y=highlight('The source tree contains unpublished work at 099f7f4. Local asset verification succeeded. A handoff is blocked pending source coordination. No baseline, publication or remote change was made.',y+13)

y=page(16,'Limitations and recommendation','A budget for the next decision',
    'The measured group is economical to reuse. A whole café delivered in one request would exceed the transfer target in either planning case.')
projections=summary['projection']['scenarios']
y=table([['Cumulative','Texture MiB','Triangles','Calls','Wire MiB'],
    ['E, measured¹',f(e['memory']),integer(m('E','Walk')['peakTriangles']),integer(m('E','Walk')['peakCalls']),f(e['transfer'])]]+
    [[k+' estimate',f(v['estimatedMiB']),integer(v['grossTriangles']),v['grossDraws'],f(v['allAtOnceMiB'])] for k,v in zip(['Lean','Dense'],projections)]+
    [['Guide','256','750,000','200','15']],[137,103,107,73,110],y)
y=para('¹ E uses peak sampled walking counts, estimated material memory and measured navigation bytes. Planning cases add gross geometry without credit for replacing primitives or frustum culling. Neither is a prediction of frame rate.',y,mode='small')
y=heading('Assumptions behind the range',y+12)
y=para('Eight physical bays remain. The denser case allows sixteen bay equivalents for the remaining books. Add two or four surface families at 6.67 MiB each. For 37 smaller furniture pieces allow 25% or 60% of one chair’s light cost, with 3,000 or 6,000 triangles each.',y)
y=para('Both cases reserve 32 MiB for the bar, plus 12 or 36 MiB for other props. The bar and miscellaneous transfer allowance is 12 or 25 MiB including non-repeated mesh data. The dense case also misses memory, triangle and draw targets. Allocation assumptions are in the adjacent JSON.',y+9)
y=heading('Conditions for wider use',y+12)
y=para('Retain the shared material and contact checks. Test smaller placement atlases and loading by area before adding content. Repeat on the second computer, and profile 1080p and startup separately. Keep A available until the slow-frame and fallback risks are acceptable.',y)
y=highlight('Conditionally approve small staged conversions. Keep the current experiment opt-in. This review ends at the two fireside bays.',y+13)
c.save()
proof=pdf.PdfDocument(dest)
assert len(proof)==16
pages=[]
for i,p in enumerate(proof):
    assert tuple(p.get_size())==(612,792)
    text=p.get_textpage().get_text_bounded()
    assert 'PHASE 2B.3D.1 AUDIT' in text and 'TECHNICAL REVIEW' in text
    pages.append(len(text))
    p.render(scale=1.3).to_pil().save(T/f'page-{i+1:02d}.png')
(T/'audit-check.json').write_text(json.dumps(dict(file=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
    pages=len(pages),textLengths=pages,dimensions=[612,792],rasterized=len(pages)),indent=2)+'\n','utf8')
print(dest,pages)
