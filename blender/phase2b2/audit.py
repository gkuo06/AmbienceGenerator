"""Generate the eight-page Phase 2B.2 audit in the established review format.

Run with Python + reportlab/pillow. Temporary dependency location: tmp/pdfs/python.
Measured evidence must exist first; no invented or placeholder results are rendered.
"""
from pathlib import Path
import sys
import json
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tmp/pdfs/python'))
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from PIL import Image

E=ROOT/'artifacts/phase2b2'
def read(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))
alignment=read('alignment.json');runtime=read('runtime-optimized.json');authored=read('authored-geometry.json')
performance=read('performance/results.json');assessment=read('performance/assessment.json')
verification=read('verification.json');devices=read('devices/selected.json')
browser=read('browser-verification.json')
original=next(r for r in performance['runs'] if r['variant']=='original')
upgraded=next(r for r in performance['runs'] if r['variant']=='authored')

for name,file in [('Segoe','segoeui.ttf'),('SegoeBold','segoeuib.ttf'),('Georgia','georgia.ttf'),('ArialBold','arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('Segoe',normal='Segoe',bold='SegoeBold',italic='Segoe',boldItalic='SegoeBold')
X=41.25;W=529.5;H=792
green=HexColor('#153f38');ink=HexColor('#213733');muted=HexColor('#536965')
styles={
 'body':ParagraphStyle('body',fontName='Segoe',fontSize=11.7,leading=16.6,textColor=ink),
 'small':ParagraphStyle('small',fontName='Segoe',fontSize=9.6,leading=13.5,textColor=muted),
 'lead':ParagraphStyle('lead',fontName='Georgia',fontSize=14.25,leading=19.65,textColor=HexColor('#42625d')),
 'h2':ParagraphStyle('h2',fontName='SegoeBold',fontSize=13.5,leading=18,textColor=HexColor('#15544a')),
 'cell':ParagraphStyle('cell',fontName='Segoe',fontSize=10.35,leading=13.6,textColor=ink),
 'head':ParagraphStyle('head',fontName='SegoeBold',fontSize=10.35,leading=13.6,textColor=white),
 'callout':ParagraphStyle('callout',fontName='Segoe',fontSize=11.25,leading=15.5,textColor=ink),
}
destination=ROOT/'Winter-Cafe-Technical-Audit-Phase-2B.2.pdf'
c=canvas.Canvas(str(destination),pagesize=(612,792),pageCompression=1)
c.setTitle('Winter Café - Phase 2B.2 Technical Audit')
c.setAuthor('Winter Café / Ambience Generator')

def tracked(text,x,y,right=False):
    c.saveState();c.setFillColor(HexColor('#285c53'))
    if right:x-=pdfmetrics.stringWidth(text,'ArialBold',8.25)+(len(text)-1)*1.09
    t=c.beginText(x,H-y);t.setFont('ArialBold',8.25);t.setCharSpace(1.09);t.textLine(text);c.drawText(t);c.restoreState()

def para(text,y,style='body',gap=7,x=X,width=W):
    p=Paragraph(text,styles[style]);_,height=p.wrap(width,740-y)
    if y+height>740:raise RuntimeError(f'Page overflow at {y:.1f}: {text[:70]}')
    p.drawOn(c,x,H-y-height);return y+height+gap

def page(number,label,title,lead):
    if number>1:c.showPage()
    tracked('L’HIVER   /   WINTER BOOKSHOP CAFÉ',X,35.5)
    tracked('PHASE 2B.2 AUDIT   ·   29 DEC 2026',X+W,35.5,True)
    c.setStrokeColor(HexColor('#91a9a1'));c.setLineWidth(.75);c.line(X,H-48.75,X+W,H-48.75)
    c.saveState();c.setFillColor(HexColor('#985226'))
    t=c.beginText(X,H-74.7);t.setFont('ArialBold',8.25);t.setCharSpace(1.13);t.textLine(f'{number:02d}   /   {label.upper()}');c.drawText(t);c.restoreState()
    c.setFillColor(green);c.setFont('Georgia',30);c.drawString(X,H-107.8,title)
    c.setStrokeColor(HexColor('#91a9a1'));c.line(X,H-753,X+W,H-753)
    tracked('AMBIENCE GENERATOR   /   TECHNICAL REVIEW',X,770)
    tracked(f'{number:02d}   /   08',X+W,770,True)
    return para(lead,122,'lead',15.5)

def table(headers,rows,widths,y,font='cell'):
    contents=[[Paragraph(escape(str(v)),styles['head']) for v in headers]]
    for row in rows:
        contents.append([Paragraph(('<b>'+escape(str(v))+'</b>') if i==0 else escape(str(v)),styles[font]) for i,v in enumerate(row)])
    t=Table(contents,colWidths=widths,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#1b5148')),
       ('ROWBACKGROUNDS',(0,1),(-1,-1),[white,HexColor('#f1f5f2')]),
       ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
       ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
       ('LINEBELOW',(0,0),(-1,-1),.5,HexColor('#cedbd6'))]))
    _,height=t.wrap(W,740-y)
    if y+height>740:raise RuntimeError('Table overflow '+str(y+height))
    t.drawOn(c,X,H-y-height);return y+height+12

def picture(name,y,height,crop=True,width=W,x=X,focus='center'):
    im=Image.open(E/name).convert('RGB')
    if crop:
        target=width/height;ratio=im.width/im.height
        if ratio<target:
            h=round(im.width/target);top=im.height-h if focus=='bottom' else (im.height-h)//2;im=im.crop((0,top,im.width,top+h))
        else:
            w=round(im.height*target);left=(im.width-w)//2;im=im.crop((left,0,left+w,im.height))
    c.drawImage(ImageReader(im),x,H-y-height,width,height,mask='auto')
    return y+height+6

def callout(text,y):
    p=Paragraph(text,styles['callout']);_,h=p.wrap(W-30,730-y);height=h+21
    if y+height>740:raise RuntimeError('Callout overflow')
    c.setFillColor(HexColor('#f8efe3'));c.rect(X,H-y-height,W,height,fill=1,stroke=0)
    c.setFillColor(HexColor('#af703e'));c.rect(X,H-y-height,3,height,fill=1,stroke=0)
    p.drawOn(c,X+15,H-y-10.5-h);return y+height+12

def mb(n):return f'{n/1e6:.2f} MB'
def mib(n):return f'{n/1048576:.1f} MiB'
def num(n):return f'{n:,}'

y=page(1,'Executive summary','Phase 2B.2 technical audit',
 'The limestone fireplace now makes an authored round trip from Blender to Three.js. The approved room and Camera D remain fixed.')
y=picture('cycles-D-1440x900.png',y,239)
y=para('Cycles / Camera D / Authored fireplace, cropped from the 1440 × 900 comparison still.',y,'small',12)
y=para('What the fireplace milestone established',y,'h2')
y=para(f'The separate master contains <b>{num(authored["objects"])} authored meshes</b> and {num(authored["triangles"])} triangles. The browser replacement contains <b>{num(runtime["triangles"])} triangles</b>, 11 material primitives and {mb(runtime["glbBytes"])} of embedded geometry and textures.',y)
y=para(f'All four landmarks remain within the two-pixel target. Exact projections differ by at most <b>{alignment["maximumProjectionErrorPixels"]:.6f} px</b> across three aspect ratios. The final application passed {verification["unitTests"]} unit tests and {verification["browserTests"]} browser tests.',y)
y=callout('Milestone finding / '+escape(assessment['milestoneFinding']),y)
y=para('Guide 02 Construction · 03 Materials and light · 04 Cycles references · 05 Camera alignment<br/>06 Browser round trip · 07 Performance · 08 Verification and handoff',y,'small')

y=page(2,'Authored construction','Stone, firebox and fuel',
 'Real dimensions and restrained detailing replace the original primitive fireplace. The surrounding café is preserved.')
y=table(['Element','Authored construction'],[
 ('Limestone','Honed hearth slabs, coursed jambs, load-bearing lintel, restrained ogee, rounded shelf and upper cornice.'),
 ('Opening and hearth','Opening 1.96 m wide, Y = 0.21-1.67 m; rear brick face Z = -5.875 m. Hearth 3.15 × 0.96 × 0.21 m.'),
 ('Firebox and metal','Individual staggered refractory bricks with 5 mm joints; solid mortar backing, dark throat, forged grate and brass finials.'),
 ('Fuel bed','Five irregular split logs, photographed bark/timber detail, end-grain rings, modeled end checks, char fragments, embers and shallow ash.'),
 ],[115,W-115],y)
y=picture('cycles-Detail-1600x1200.png',y,200,focus='bottom')
y=para('Detail / 1600 × 1200 Cycles still. Static volumetric flame study; no fluid simulation or animation cache.',y,'small',10)
y=para('Approved anchors and source ownership',y,'h2')
y=para('The sign and coffee remain original objects. Both brass finial mesh origins remain at (+/-0.82, 0.43, -5.18) m. The original fireplace is retained in a hidden reference collection; the baseline master is preserved separately.',y)
y=para('Scope boundary / Furniture, bookshelves, architecture and other room materials remain at their existing development level.',y,'small')

y=page(3,'Materials and illumination','Surfaces with physical detail',
 'Editable Blender shaders provide the source appearance. Baked PBR maps and vertex tints carry the authored detail into the browser.')
y=table(['Material group','Surface treatment'],[
 ('Limestone','Sedimentary structure, small calcite inclusions, pores, subdued color variation and softened stone edges.'),
 ('Firebrick / mortar','Clay aggregate, rough fired surfaces, individual mortar joints and darker soot toward the throat.'),
 ('Timber / bark','CC0 photographic grain and bark relief, heat-darkened color, physical UV scale and irregular split profiles.'),
 ('End grain / char / ash','Distorted annual rings, modeled checks, cellular char cracks, emissive fissures and mineral fines.'),
 ('Iron / brass','Conductive metallic response, restrained oxidation/patina, roughness variation and shallow surface relief.'),
 ],[119,W-119],y)
y=para('Baking and runtime texture choices',y,'h2')
y=para('UV0 retains physical tiling; UV1 stores local contact occlusion baked over a 0.18 m distance. Albedo contains no baked room illumination. Browser maps use 256-1024 px images, 4:4:4 JPEG encoding and separate color/data interpretation. Lossless bakes and 2K source photographs remain in the authoring directory.',y)
y=para('Stationary lighting evaluation',y,'h2')
y=para('Cycles uses shadowed sources inside the firebox, soft reflected fill, a cool edge and indirect bounces. AgX preserves the limestone and dark cavity. The WebGL firelight has a cached local shadow; its original animated flame shader is retained. These two lighting systems are intentionally not identical.',y)
y=para('Source attribution / Rob Tuytel, <link href="https://polyhaven.com/a/bark_brown_01" color="#15544a">Bark Brown 01</link> and <link href="https://polyhaven.com/a/rough_wood" color="#15544a">Rough Wood</link>, Poly Haven, <link href="https://polyhaven.com/license" color="#15544a">CC0 1.0</link>. Eight downloaded maps have recorded URLs, byte sizes and checksums. All geometry is original project work.',y,'small',10)
y=callout('Transfer limit / The browser retains simplified flame animation, local AO and environment reflections. It does not receive Cycles indirect lighting or the stationary volume shader.',y)

y=page(4,'Cycles rendering','Reference frames and devices',
 'Low-resolution previews guided material and lighting revisions before the final stills. Device selection was based on actual rendered frames.')
y=picture('cycles-A-1440x900.png',y,176)
y=para('Entrance Camera A / Original exported pose. The room remains procedural around the authored fireplace.',y,'small',10)
y=table(['Device / backend','Cold render','Warm render'],[
 (r['device']+(' / RTX 4080 Laptop' if r['device'] in ('CUDA','OPTIX') else ' / Intel Arc' if r['device']=='ONEAPI' else ' / Core Ultra 9 185H'),
  f'{r["renders"][0]["seconds"]:.3f} s',f'{r["renders"][1]["seconds"]:.3f} s') for r in devices['reports']], [297,116.25,116.25],y)
y=para('Blender 5.3.1. Original scene, 480 × 300, 16 samples, 12 CPU threads, two renders per backend. CUDA was selected. Warm timings are a local comparison, not a general hardware ranking.',y,'small',10)
render_rows=[]
for name in ['cycles-D-1440x900','cycles-D-1920x1080','cycles-Detail-1600x1200','cycles-A-1440x900','cycles-D-2560x1080']:
    r=read(name+'.json');render_rows.append((f'{r["view"]} / {r["width"]} × {r["height"]}',str(r['samples']),f'{r["seconds"]:.1f} s'))
y=table(['Final still','Max samples','Render time'],render_rows,[297,116.25,116.25],y)
y=para('All final frames: CUDA, denoising enabled, adaptive threshold 0.006. Timings exclude application startup and scene load.',y,'small')

y=page(5,'Camera alignment','The original projection holds',
 'Camera D retains its pose, 67-degree vertical field of view, clipping and projection. Geometry-derived landmarks verify the round trip.')
y=picture('overlay-D-1440x900.png',y,W*900/1440,crop=False)
y=para('Overlay / 50% authored Three.js + 50% Cycles. Cyan rings: Three.js; magenta crosses: Blender. Material differences do not imply projection drift.',y,'small',9)
rows=[]
for p in alignment['profiles'][0]['landmarks']:
    rows.append((p['name'],', '.join(f'{n:.3f}' for n in p['blenderPixel']),f'{p["errorPixels"]:.6f}',f'{p["measuredReferenceErrorPixels"]:.4f}'))
y=table(['Landmark','Blender x, y','Exact Δ px','Measured Δ px'],rows,[150,160,105,114.5],y)
y=para('Upper-left pixel origin. Measured references: sign (573, 87), left finial (441, 691), right finial (785, 583), coffee (896, 618). All are below 2 px. The 1920 × 1080 and 2560 × 1080 checks preserve vertical framing and reveal more lateral context.',y,'small')

y=page(6,'Browser round trip','An isolated, replaceable asset',
 'The existing AssetLibrary loads one fireplace-only GLB. Unrelated global batches, source geometry and collision proxies remain available.')
y=picture('comparison-D-1440x900.png',y,W*948/2880,crop=False)
y=para('Matched Camera D / Original procedural fireplace on the left, authored replacement on the right.',y,'small',10)
o=original['benchmark'];a=upgraded['benchmark'];om=original['scene']['resources'];am=upgraded['scene']['resources']
y=table(['Runtime measure / Camera D','Original','Authored'],[
 ('Submitted triangles',num(o['triangles']),num(a['triangles'])),('Draw calls',o['drawCalls'],a['drawCalls']),
 ('Renderer textures resident',o['textures'],a['textures']),
 ('Estimated material texture storage',mib(om['estimatedTextureBytes']),mib(am['estimatedTextureBytes'])),
 ('Additional fireplace download','0',mb(runtime['glbBytes'])),
 ('Embedded texture payload','0',mb(runtime['embeddedTextureBytes'])),
 ],[267,131.25,131.25],y)
y=para('Replacement and failure behavior',y,'h2')
y=para('Loading validates bounds before hiding 26 original visible meshes. The sign and all 79 colliders remain unchanged. A missing GLB restores the original frame; late completion after disposal is released safely. Shared geometry, materials and textures are disposed through the world-owned library.',y)
y=para('The runtime asset has 11 material primitives and 34 encoded images. Texture-object count can exceed image count because UV-channel variants share an image source. Storage estimates deduplicate matching source/upload state; they exclude GPU driver overhead, shadow maps and other render targets.',y,'small')

y=page(7,'Matched performance','Six one-minute measurements',
 'Three original and three authored Camera D runs use the same browser, viewport, quality, motion settings and frame cap.')
rows=[]
for r in performance['runs']:
    b=r['benchmark'];f=b['frameMs'];rows.append((r['variant'].title()+' '+str(r['round']),f'{f["median"]:.2f}',f'{f["p95"]:.2f}',f'{f["p99"]:.2f}',str(b['gaps']['over33_3ms']),f'{b["elapsedMs"]/1000:.2f}'))
y=table(['Run','Median ms','p95 ms','p99 ms','>33.3 ms','Seconds'],rows,[132,80,75,75,88,79.5],y)
y=para(escape(performance['protocol']),y,'small',10)
y=para('Tail investigation',y,'h2')
for paragraph in assessment['paragraphs']:y=para(escape(paragraph),y)
y=table(['Variant','CPU submit median range','GPU median range'],assessment['timingRows'],[125,202.25,202.25],y)
y=para('GPU / '+escape(upgraded['state']['gpu'])+'<br/>Browser / '+escape(performance['browser'])+' · Windows · '+escape(performance['cpu']),y,'small',10)
y=callout(escape(assessment['performanceFinding']),y)

y=page(8,'Engineering handoff','Verification and remaining work',
 'The authored scene, optimized asset, camera evidence and reproducible scripts are retained separately from the original baseline.')
y=table(['Check','Observed result'],[
 ('Application checks',f'{verification["unitTests"]} unit tests and {verification["browserTests"]} browser tests passed; TypeScript and production build passed.'),
 ('Interaction regression','Five D sit/suspend/resume/stand cycles; zero first-resume delta and stable resources. Full circuit, collisions, focus loss and reduced motion passed.'),
 ('Baseline preservation','67 recorded files still match SHA-256 checksums, including the original master, Phase 2A/2B.1 artifacts and earlier audits.'),
 ('Resource ownership','Real GLB/PBR loading, texture channels, cache reuse, fallback, pending-load disposal and one-time shared-resource cleanup passed.'),
 ],[136,W-136],y)
y=para('Reproduce and review',y,'h2')
y=para('Use <b>fireplace:preserve → fireplace:author → fireplace:bake → fireplace:export → fireplace:verify</b>. Then build the application, capture its references and run <b>fireplace:compare</b>. <b>fireplace:final</b> generates the Cycles stills; <b>fireplace:benchmark</b> records the matched minute runs.',y)
y=para('Original master / blender/baselines/phase2b1/winter-cafe-master.blend<br/>Authored scene / blender/authored/phase2b2/fireplace-authored.blend<br/>Runtime asset / public/assets/fireplace/fireplace-v1.glb<br/>Evidence / artifacts/phase2b2/REPORT.md<br/>Pipeline / blender/phase2b2/README.md',y,'small',12)
y=para('Next work within the existing plan',y,'h2')
y=para('Keep named backups before hand-editing the scripted master. A later optimization pass can evaluate KTX2 and lower material counts against the same camera benchmark. Surrounding furniture and room surfaces remain future artistic work; do not fold them into the fireplace asset.',y)
y=callout('Remaining limits / '+escape(assessment['remainingLimitations']),y)
c.save()
print('AUDIT',destination,'bytes',destination.stat().st_size)
