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
E=R/'artifacts/phase2b3e'
T=Path(sys.argv[1]).resolve()
T.mkdir(exist_ok=False,parents=True)
dest=T/'Winter-Cafe-Technical-Audit-Phase-2B.3E.pdf'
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
a,b,d=m('B'),m('C'),m('D')
modes={'B':'Expanded','C':'Live','D':'Static'}
renders={}
for v in 'D A F Walk Aisle Other Stone Table Detail Low Cloth Mid Early Late'.split():
    for k,stem in dict(A='baseline/A',B='baseline/B',C='release/C',D='static/D',
                        P='structure/C',Q='lighting/C',R='detail/C',S='review/C',Y='reference/Cycles').items():
        renders[k+v]=dict(filename=stem+'-'+v+'.png')
    ref='../phase2b3d/reference' if v in ('A','D','Walk') else '../phase2b3d1/reference' if v in ('Cloth','Detail','F') else 'approved'
    renders['X'+v]=dict(filename=f'{ref}/Cycles-{v}.png')
p=read('release/supports.json')
release=read('release.json')
def initials(k):return 'B · 3D.1' if k=='B' else 'C · Live' if k=='C' else 'D · Static'
fonts=Path(os.environ.get('WINDIR',''))/'Fonts'
sans,bold,serif='Helvetica','Helvetica-Bold','Times-Roman'
if all((fonts/f).is_file() for f in ('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
    sans,bold,serif='Segoe','SegoeBold','Georgia'
    for label,fontfile in zip((sans,bold,serif),('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
        pdfmetrics.registerFont(TTFont(label,str(fonts/fontfile)))
pine='#173f37';body='#203832';grey='#47605b';ochre='#93532b'
X=41;W=530;H=792
c=Canvas(str(dest),pagesize=(612,H),pageCompression=1,invariant=1)
c.setTitle('Winter Café / Phase 2B.3E / The fireside vertical slice')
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
    face('PHASE 2B.3E AUDIT     /     31 DEC 2026',35,8.9,x=571,right=True)
    rule(48)
    face(f'{i:02d}    /    '+rubric.upper(),73,9,bold,ochre)
    face(title,108,28.5,serif)
    rule(752)
    face('AMBIENCE GENERATOR    /    TECHNICAL REVIEW',770,8.7)
    face(f'{i:02d}    /    27',770,8.7,x=571,right=True)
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
    picture(l,y,X,258,h,crop)
    picture(r,y,X+272,258,h,crop)
    return max(cap(lc,y+h,X,258),cap(rc,y+h,X+272,258))


def figure(key,y,caption,width=W):
    # A caption shares both edges with its image, even for inset figures.
    left=X+(W-width)/2
    return cap(caption,picture(key,y,left,width),left,width)


def plate(num,rubric,title,intro,img,details):
    # Keep one paper size and a full uncropped frame. Only the two lower
    # details magnify the screenshot, using source pixel coordinates.
    y=page(num,rubric,title,intro)
    y=figure(img,y,'C    /    Interactive Three.js · 1440 × 900, Balanced, DPR 1. Details below are from the same frame.')
    for x,(crop,label) in zip((X,X+272),details,strict=True):
        end=picture(img,y,x,258,crop=crop)
        assert abs(end-y-154.8)<.01
        cap(label,end,x,258)


def two(a1,a2,t1,t2,y):
    span=min(407,(742-y-62)*.8)
    left=X+(W-span)/2
    for key,label in [(a1,t1),(a2,t2)]:
        assert pdfmetrics.stringWidth(label,bold,9.4)<=span,label
        face(label,y+9,9.4,bold,ochre,left)
        y=picture(key,y+16,left,span)+15
    assert y<755,y

y=page(1,'Executive summary','The fireside vertical slice',
    'A reader has left a cup, a clothbound book and a pair of folded glasses beside the fire. The room still responds to the visitor.')
y=figure('CD',y,'LIVE BROWSER   /   Camera D, 1440 × 900. The picture is a direct frame from the playable scene.',468)
y=para(f"The new setting keeps the two fitted bays, both armchairs and the original seat. It adds {f(b['memory']-a['memory'])} MiB of estimated texture storage and {f(b['transfer']-a['transfer'])} MiB of transfer to the expanded room. The largest visible change comes from the light on the materials already in view.",y)
y=table([['Hardware trial','Seated FPS','Walk FPS','GPU seated','p99 seated']]+[
    [initials(k),f(m(k)['fps']),f(m(k,'Walk')['fps']),f(m(k)['gpu'])+' ms',f(m(k)['p99'])+' ms'] for k in 'BC'],[125,97,95,107,106],y+13)
highlight('CONDITIONALLY APPROVE   /   Keep the seat as an artistic reference. Retain the opt-in switch until the second machine, cold loading and long frame intervals have been reviewed.',y)

y=page(2,'Art direction','Winter light, close company',
    'The approved 3C interior establishes the balance of warm reading pools, blue window light and dark walnut. It also gives the table a precise role in the composition.')
y=figure('XA',y,'OFFLINE  /  Approved 3C, entrance A. The gallery, lighting and espresso counter belong to the offline edition.',466)
y=pair('XD','XTable','3C · The left pier frames the reader’s view.','3C · The small personal objects leave room for the cup.',y,148)
para('The concept puts the fireplace at the centre of a winter bookshop. From the armchair, the details closest to the reader take priority. A gilt line on the rim, a brass chair shoe and the shadow under a saucer should bear close inspection.',y)

y=page(3,'Baseline study','What the first conversion left open',
    'The chair and two bookcases already carry convincing profiles. Pale timber, uniform light, a printed rug and a heavy table edge make them look like separate additions.')
two('AD','BD','A    /    ORIGINAL BROWSER      ·      Phase 2B.2','B    /    EXPANDED BROWSER      ·      Phase 2B.3D.1',y)
plate(4,'Camera D','By the fire',
    'The live browser view keeps the original seating position and 67° vertical field of view. The fire and the opposite chair frame the reading table.',
    'CD', [((375,456,795,708),'Firebrick, split oak and the iron grate.'),
           ((1010,432,1440,690),'Piping and woven fabric on the opposite chair.')])

y=page(5,'Matched browser views','The same seat, before and after',
    'Look at the depth of the mortar, the light below the mantel, and the way the rug and the table meet. The same camera and canvas serve both images.')
two('BD','CD','B    /    EXPANDED      ·      Existing lighting, chair and shelf study','C    /    LIVE      ·      New materials, contact, light and motion',y)

y=page(6,'Against the master','Where the images still diverge',
    'The pier moved from 214 to 160 in output luma, close to 163 in Cycles. The stair return remains dark at 13 versus 47. These are fixed patch medians on a 0–255 scale.')
two('XD','CD','OFFLINE    /    3C      ·      Path traced, earlier shelf lamp and original log stack','BROWSER    /    3E      ·      Inset lamp, reseated oak and real-time fire',y)

y=page(7,'Fireplace and masonry','Light inside the opening',
    'Stone should read as a mass around a hot recess. A darker soffit and soft changes in brightness give the flame somewhere to cast light.')
y=figure('CStone',y,'C    /    Masonry inspection. The iron, finials, firebrick and limestone retain the 2B.2 authored profiles.',472)
y=pair('BStone','YStone','Expanded browser · The opening was lit almost evenly.','3E Cycles · The offline reference retains the 3C fire.',y,137)
para('The shader retains the baked grain and normals. It shades the inside lip, tapers the upper brick light towards soot and softens the cream pier in shadow. The remaining angular ash and coarse bark are most visible at this distance.',y)

y=page(8,'Movement','Where the flame meets the wood',
    'Three curved layers sit among the logs. Depth testing lets the oak cross in front of the fire. A slower signal also changes the ember bed and local bounce.')
frames=read('motion/C-motion.json')['frames']
for i in [0,9]:
    names=[f'motion/C-{n}.png' for n in (i,i+5)]
    labels=[f"Live · {(frames[n]['at']-frames[0]['at'])/1000:.2f} s" for n in (i,i+5)]
    y=pair(*names,*labels,y,169,(340,305,822,643))
y=para('Moving noise changes the width and height of individual tongues. The flame layers share one draw. Rising vapour is a second, translucent draw over the liquid. Across 16 frames, the mean channel range was 17.8 above the cup and 0.7 beside it. The foreground flames can still look like ribbons at grazing angles.',y)
highlight('Static mode holds the flame field and local firelight fixed and omits steam. Reduced motion freezes the local clock. A resumed step is limited to 100 ms.',y+15)

y=page(9,'Upholstery','Two places to sit',
    'Oat and loden share their silhouette and weave. Each receives a separate placement bake, a contact receiver and a small grazing highlight.')
y=figure('CCloth',y,'C    /    Standing over the oat chair. The piping is geometry. The fabric shading uses the shared surface atlas.',476)
y=pair('CLow','YLow','Browser · Brass shoes meet the knotted surface.','Cycles · Offline fabric has more convincing softness.',y,146)
para('The dark area beneath the cushion is deliberate. The lower shell still has a visible seam at a very low angle. Compare both editions before changing the normal map or allocating more triangles.',y)
plate(10,'Tabletop inspection','The reading table',
    'At an eye height of 99 cm, the walnut top fills the foreground. A porcelain cup and saucer sit beside the gilt cloth binding and folded reading glasses.',
    'CTable', [((458,589,858,829),'Walnut grain and the brass line at the turned rim.'),
               ((766,404,1006,548),'The ribbon bookmark and folded brass frames.')])

y=page(11,'Close work','Traces of a reader',
    'The rounded top is a 94 cm walnut disc with a turned foot and two narrow lines of brass. The cup was the fixed point around which the rest of the still life was arranged.')
y=pair('BTable','CTable','3D.1 browser · The old cup and rectangular book.','3E browser · The reader can pick out the book edge.',y)
picture('CTable',y,X,258,192,(413,369,711,591))
picture('CTable',y,X+272,258,192,(686,300,1000,534))
y=max(cap('The saucer supports a separate ceramic foot.',y+192,X,258),cap('A bookmark and folded frames leave the cup within reach.',y+192,X+272,258))
y=para('The coffee surface stays at 686 mm. The lip rolls inward to form the wall, the handle follows a curved path and a narrow meniscus catches the light. The book has fifteen gathered page bands under a generated cloth cover. The folded brass frames omit refractive lenses.',y)
highlight('The title Les neiges de la ville is original. The book sits further to the right than in the first pass, so the cup no longer hides the binding from Camera D.',y+14)

y=page(12,'Textiles and timber','One continuous parquet field',
    'A woven star motif anchors the seating group. Longitudinal grain changes direction at the butt joints of the walnut floor.')
y=cap('BROWSER    /    Low inspection, 226 mm above the finished floor. The rug has a rolled perimeter and a 28 mm crown.',picture('CLow',y))
y=para('The rug reuses the project’s 3B merino design. A small, distance-limited variation in the reflected light suggests the pile. It has no displaced fibres. The hardwood uses the existing 3A wood photograph. Each 120 × 600 mm plank has its own grain crop, tone and finish.',y)
y=heading('Continuity beyond the rug',y+17)
para('A common surface supplies the ground floor and gallery. World depth sets the repeat on both slabs. The walking route has no boundary between the new and old parquet. The long grain crosses the rounded table rim continuously after a close inspection exposed a kink in the first UV layout.',y)

y=page(13,'The fitted library','A light between the books',
    'The small lamp now has a real supporting board in the browser and the new offline edition. The two surrounding runs of bindings preserve space around its pleated shade.')
y=figure('CDetail',y,'BROWSER    /    Reading lamp, bay 03. Warmth falls away across the spines and into the bay beside it.',456)
y=pair('XDetail','YDetail','Approved 3C · Projecting shelf and full-size lamp.','3E Cycles · Light and shade inside the cabinet.',y,141)
para('At 59% of its original size, the lamp stands 295 mm tall. Its foot rests at 1.2545 m and begins 32.9 mm behind the board edge. Each adjacent run clears the shade by about 30 mm. Only the obsolete ledge and its trim are removed from the offline cabinet.',y)

y=page(14,'Colour and light','Keep the light in the room',
    'No preset depends on where the visitor looks. The shadows, the glow inside a shelf and the polish on the floor stay attached to the same surfaces.')
y=pair('PWalk','CWalk','Structure pass · The seat and stone share a strong fill.','Live · The warmest patch now falls inside the firebox.',y,162)
y=heading('Indirect light and contact',y)
y=para('The 3D.1 light textures still replace diffuse sky light on the chairs and bays. Their alpha channels modulate diffuse environment light. Their contact masks remain specific to the floor positions. A warmer pool near the inset shade and darker shelving backs are evaluated in linear space.',y)
y=heading('Finish and reflection',y+14)
y=para('The alcove fill drops from 18 to 6. The existing point light supplies a short, fluctuating direct contribution. The finish approximates a reflection of the opening on the walnut with the reflected view ray and a soft falloff. This is a local highlight. It cannot reflect a passing object or resolve full occlusion.',y)
y=heading('Limits of the treatment',y+14)
y=para('Tone mapping stays at ACES Filmic with exposure 1.12, an sRGB output and the inherited environment map. Local shadow and colour terms are art directed. There is no second environment pass, extra shadow light or real-time transport solver.',y)
highlight('From the entrance, warm ground-floor shelving still gives way to a comparatively bright gallery. A full-room lighting design needs a separate pass.',y+15)

y=page(15,'Iterative review','What changed after inspection',
    'Four working passes exposed different problems. These are development screenshots. The final, corrected release is shown on pages 4, 10 and 16.')
y=pair('PD','QD','01  /  Structure. Moved the hardback out from behind the cup. Rechecked scale against the coffee landmark.',
       '02  /  Light. Brought back gradation on the stair return and isolated the lamp stem from the shade.',y,160)
y=pair('RD','SD','03  /  Detail. The first flames covered the oak. Thinner cores and a deeper layer restored the grain.',
       '04  /  Contact. This pass exposed buried frames and intersecting logs. Both were corrected before timing.',y,160)
para('A final full-size inspection showed a zigzag at the junction of the flat walnut and the turned rim. The release follows the profile through that junction. It also uses world depth for the gallery parquet. Both pre-finish and final performance series remain available.',y+4)
plate(16,'Walking height','Approaching the hearth',
    'From a standing eye height of 1.66 m, the left seat is just outside the frame. The inset lamp and the east bay share a single set of surface textures.',
    'CWalk', [((485,195,735,345),'The inset lamp between the bindings.'),
              ((622,626,1032,872),'The chair’s brass feet rest on the woven rug.')])

y=page(17,'Across the café','What remains beyond the slice',
    'The continuous floor helps on the approach. Viewed from further away, the older café tables, gallery, lights and simplified architecture are still apparent.')
two('CA','CF','BROWSER    /    A      ·      Doorway, looking towards the hearth','BROWSER    /    F      ·      The diagonal view from the candlelit corner',y)

y=page(18,'Navigation','Between the aisle and the seat',
    'A good seated composition also needs to hold together on foot. The same material response follows the visitor from the aisle to the side of the chair.')
y=pair('CAisle','COther','Approach · Diagnostic centre aisle.','Reverse · Virtual eye over the opposite armchair.',y)
y=pair('CEarly','CLate','25% · Start of the diagnostic move.','75% · Closer to the left chair.',y)
y=para('The actual seat action uses a fade and switches pose at the midpoint. These extra poses interpolate the position and orientation to expose clipping during a possible future transition. They do not change the controls. The matched-image viewer includes the 50% pose.',y)
highlight('The nearby bookcase and chair remain in place through entry and exit. Reverse inspection reveals the older, simpler shelves on the other side of the fireplace.',y+13)

y=page(19,'Physical validation','Contacts in millimetres',
    'The verification utility replays triangles captured from the running scene. A seat, cup or stack cannot pass on the strength of its bounding box alone.')
y=table([['Pair','Measured gap','Interpretation'],
 ['Rug to floor','0.0000 mm','Rounded perimeter, level centre'],
 ['Pedestal to rug','0.0000 mm','Foot rests on the 28 mm crown'],
 ['Top to pedestal','0.0000 mm','Joined at 499 mm above the floor'],
 ['Saucer and cup','0.0000 mm','Seat inside the ceramic well'],
 ['Book to table','0.0000 mm','Gilt cover print offset by 0.14 mm'],
 ['Temple arms to table','0.0004 mm','First sweep penetrated by 0.606 mm'],
 ['Planter to floor','0.0000 mm','Inside the east return'],
 ['Five logs','< 0.011 mm','Two on iron and three on timber']],[148,113,269],y)
y=heading('How to read the log result',y+1)
y=para('The earlier five pieces overlapped one another. The correction welds matching material seams for analysis and moves each whole piece with its bark and cracks. Projected triangle vertices and edge crossings give the smallest signed vertical gap. The verification tolerance is 0.15 mm. This checks geometric support. Dynamic stability and friction remain untested.',y)
y=heading('Reuse and regression',y+14)
y=para('Furniture contacts use 0.5 mm tolerance. Six deliberate lifts and penetrations failed as expected. The unchanged shared buffers and placements carry forward 180 support checks, including 160 books and eight chair shoes. The spindles fit inside the brass collars. Thin mouldings attach directly to the stair side.',y)
highlight('The four Camera D landmarks remain within 0.56 pixels of their recorded upper-left pixel coordinates at 1440 × 900.',y+12)

y=page(20,'Optimization','Spend detail where it reads',
    'One local module creates the foreground on demand. Rigid-part spans survive draw consolidation so the verifier can recover individual supports.')
geo=release['meshes']
tri=lambda *names:integer(sum(geo[n]['triangles'] for n in names))
y=table([['Mesh family','Triangles','Runtime decision'],
 ['Two chairs and two bays','35,658','Shared 3D.1 atlas and one chair geometry'],
 ['Table and foot',tri('Marquetry'),'Continuous profile with a wood veneer'],
 ['Cup, handle, liquid',tri('Ivory','Café noir'),'Glaze and dark liquid separated'],
 ['Book and cover',tri('Binding','Les neiges'),'Gathered pages and a generated cover'],
 ['Brass and glasses',tri('Burnished'),'One shared metal draw'],
 ['Rug',tri('Merino'),'Rounded, mapped textile'],
 ['Stair detailing',tri('Stiles'),'Five panels with grain along the stiles'],
 ['Bay tree',tri('Laurus'),'Folded leaves and branching stems'],
 ['Flame and vapour','74','One depth-tested batch plus steam']],[167,83,280],y)
y=para('The new batches replace ten old pieces. Nine additive strips give way to a single three-layer flame draw plus vapour. The full Blender café is absent from the runtime. Visible counts vary by pose and culling.',y)
highlight('The brass batch contains more triangles than the table it trims. Reduce small ring segments first when preparing a lower-cost tier. Keep the close ceramic profile and the chair silhouettes.',y+14)

y=page(21,'Resource budget','What the new finishes cost',
    'HTTP bytes measure the journey to the machine. The texture estimate measures the allocations expected after decoding or transcoding, including mip levels.')
y=table([['Camera D','B · Expanded','C · Live','D · Static','Aim']]+[
    [name]+[f(row[field],precision) for row in (a,b,d)]+[aim]
    for name,field,precision,aim in [('Draw calls','calls',0,'< 120'),('Triangles','triangles',0,'< 350,000'),
      ('Geometry count','geometries',0,'Monitor'),('Texture count','textures',0,'Monitor'),
      ('Texture MiB','memory',2,'< 125'),('Transfer MiB','transfer',2,'< 15')]], [135,105,90,94,106],y)
y=heading('Plates used by C and D',y)
y=table([['Resource','Resolution','Purpose'],
 ['Merino','2048 × 848','sRGB knot field, UASTC with WebP retry'],
 ['Parquet','1024 × 1024','sRGB plank albedo, UASTC with WebP retry'],
 ['Cut','1024 × 1024','Linear, two slopes and roughness, lossless WebP'],
 ['Veneer','768 × 768','sRGB table, stiles and rails, WebP'],
 ['Binding','384 × 512','Local canvas, no extra transfer']],[105,111,314],y)
y=para('The estimate excludes shadow targets, transient staging, driver bookkeeping and the small snow sprite. Hidden or empty procedural batches can remain represented in the material inventory. All new materials are requested by the opt-in mode. There is no deferred network tier in this edition.',y)
highlight('The same two chair instances keep their own shadow receivers. No light atlas was added. All five block-compressed images use the existing transcoder. The new rug and parquet loaded as BC7.',y+12)

TRACE="The trace caught a 550.8 ms walking interval. A 551.97 ms CollectDawnInfo task on Chromium’s GPU thread started 3.2 ms before the gap. No new requests, monitored uploads, shader work or garbage collection coincided with it. Calibration drift was 0.037 ms. The buffer reported no loss."
RESOLUTION="The live seat held 60 FPS at 720p. At 1080p it fell to 50.01 FPS with a 17.91 ms median GPU cost. The 1080p expanded seat also logged a 548.6 ms gap. Use the short runs as diagnostics."
SOAK="Requests held at 25, DOM nodes at 315 and listeners at 63. The run still had 42 gaps above 33.3 ms. A 533.8 ms pause and a 20.6 ms p99 in minute two deserve follow-up."
PRESERVE="The deep check passed for 126 local files. No approved assets were missing or changed. The r2 reference is pinned. A dry run stopped on uncommitted source. The exchange has no accepted baseline or receipt. A first local preparation would involve 1.26 GiB of unique data."

y=page(22,'Hardware qualification','Frame delivery on Intel Arc',
    'The private desktop used the hardware renderer at 1440 × 900, Balanced, DPR 1 and the normal 60 FPS limit. Each row represents three one-minute trials.')
def performance(k,v):
    row=m(k,v)
    return [k+' / '+('Seat' if v=='D' else 'Walk')]+[f(row[field]) for field in ['fps','median','p95','p99','cpu','gpu']]
y=table([['Mode','FPS','Mid','p95','p99','CPU','GPU']]+[performance(k,v) for k in 'BCD' for v in ['D','Walk']],[89,73,74,74,74,73,73],y)
y=para('All durations in milliseconds. FPS uses total frames over measured time. Other columns show the middle of three trial statistics. CPU measures submission. GPU uses asynchronous elapsed queries. Warm-up frames are excluded. The middle rotation reverses the route order.',y,mode='small')
y=heading('GPU time per frame   /   milliseconds',y+19)
for k in 'BCD':
    for v in ['D','Walk']:
        t=m(k,v)['gpu']
        face(initials(k)+'  /  '+('seat' if v=='D' else 'walk'),y+13,9.3,sans)
        c.setFillColor(color('#e5ebe6'));c.rect(192,H-y-15,315,11,fill=1,stroke=0)
        c.setFillColor(color('#236054' if v=='D' else '#ae703d'));c.rect(192,H-y-15,315*t/18,11,fill=1,stroke=0)
        c.setStrokeColor(color('#263e37'));c.line(192+315*13/18,H-y-18,192+315*13/18,H-y-1)
        face(f(t),y+13,9.5,bold,x=570,right=True)
        y+=20
y=para('The rule denotes the 13 ms GPU goal. The 60 Hz frame period is 16.67 ms. The test uses an Intel\u00a0Core\u00a0Ultra\u00a09\u00a0185H, Intel Arc integrated graphics, ANGLE D3D11 and Chromium '+summary['machine']['browser']+'.',y+9)
highlight(f"Relative to the expanded seat, the live setting adds {signed(b['gpu']-a['gpu'])} ms to median GPU time. The live versus static difference is {signed(b['gpu']-d['gpu'])} ms. Each individual trial remains in the JSON.",y+14)

y=page(23,'Frame pacing','The intervals an average hides',
    'A near-target p99 can coexist with long gaps. Every measured interval counts. Totals cover three minutes per row.')
def gaps(k,v):
    r=m(k,v)
    return [initials(k),v,f(r['worstP99']),integer(r['over20']),integer(r['over33']),f(r['worst'])]
y=table([['Mode','View','Peak p99','> 20 ms','> 33.3 ms','Worst ms']]+[gaps(k,v) for k in 'BCD' for v in ('D','Walk')],[114,63,85,85,91,92],y)
longest=summary['outliers'][0]
y=para(f"The longest final interval was {f(longest['ms'])} ms in {longest['run']}, roughly {f(longest['secondsFromStartApprox'],1)} seconds after the browser metadata timestamp. The pre-finish B walk also recorded a 637.5 ms gap. Those untraced trials cannot establish a cause.",y)
y=heading('Separate diagnostic trace',y+15)
tr=summary['trace']
y=para(TRACE,y)
y=para('The timed series has no instrumentation that forces completion of the GPU queue. Other pauses could involve presentation, host scheduling, contention, shader work or the driver. A similar duration alone cannot identify a shared cause.',y+12)
highlight('Static seat trial 3 had 736 intervals above 20 ms and a 22.4 ms maximum. The 240 Hz follow-up caught one 20.9 ms interval followed by 12.5 ms. The original cluster remains unexplained.',y+15)

y=page(24,'Loading and scale','Cold starts and wider frames',
    'Starting a fresh browser process is different from opening another context after a shader has already been used. Neither observation clears the machine’s disk or driver caches.')
def loads(k):
    cold=summary['cold'][k]
    later=summary['load'][k]
    return [initials(k),f(cold['readyMs']/1000),f(later['first']/1000),f(later['laterMedian']/1000),f(later['decoder'],1),f(later['newMaps'],1)]
y=table([['Mode','Cold s','First s','Later s','Decoder ms','Plates ms']]+[loads(k) for k in 'BCD'],[108,73,72,79,103,95],y)
y=para('Cold is a separate process. First is the first observation within the rotated process. Later is the median of its next five contexts. Decoder preparation and surface acquisition can overlap other work. Time to first fully drawn frame includes navigation and initialization.',y,mode='small')
y=heading('Resolution checks   /   one 12-second sample per cell',y+15)
rows=[['Buffer','Mode','Seat FPS','Walk FPS','Seat GPU','Walk GPU']]
for dims,series in summary['resolution'].items():
    for k in 'BCD':
        seat,walk=series[k+'-D'],series[k+'-Walk']
        rows.append([dims.replace('x',' × '),k,f(seat['fps']),f(walk['fps']),f(seat['gpu']),f(walk['gpu'])])
y=table(rows,[111,59,89,90,90,91],y)
y=para(RESOLUTION,y)
highlight('Keep cold startup as an explicit acceptance check. This machine’s measurements include shader compilation, decoding and browser scheduling. They do not isolate network latency.',y+14)

y=page(25,'Performance controls','Fifteen minutes by the fire',
    'The continuous seat check samples the same world once a minute. The browser receives no forced collection request. JavaScript heap and driver residency remain separate measurements.')
end=summary['endurance']
points=end['points']
heap=end['heapMiB']
y=table([['Minute','Live heap','FPS','p99 ms','GPU ms','Textures','Geometry']]+[
  [i+1,f(heap[i])+' MiB',f(points[i]['fps']),f(points[i]['p99']),f(points[i]['gpu']),points[i]['textures'],points[i]['geometries']]
  for i in (0,4,9,14)],[64,96,62,70,76,79,83],y)
y=para(f"Live heap ranged from {f(min(heap))} to {f(max(heap))} MiB. "+SOAK,y)
y=heading('What can a single visual feature cost?',y+17)
costs=summary['costs']
y=table([['Disabled in isolation','Controls ms','Disabled ms','Difference ms']]+[
    [k.capitalize(), ' / '.join(f(q) for q in s['controlsMs']), f(s['disabledMs']),signed(s['differenceMs'])]
    for k,s in costs.items()],[178,120,113,119],y)
y=para('These short GPU observations compare an eight-second intervention with the adjacent complete controls. Positive differences indicate time recovered. Effects overlap. Small changes can reverse with load. The shadow check suppresses all sampled shadows, including those already present in the baseline.',y)
highlight('Local light response and the layered flames give the strongest visual return. Keep both. The static setting isolates motion and steam. Shadow sampling also serves the rest of the café.',y+15)

y=page(26,'Regression and preservation','Keep the edition recoverable',
    'The opt-in layer shares the working library. Its material, lighting and geometry failures have explicit recovery tests. The source masters remain independent of the browser build.')
tests=summary['verification']['tests']
y=table([['Check','Recorded outcome'],
 ['Application',f"TypeScript and production build passed. {tests['unit']} unit tests."],
 ['Browser',f"{tests['browser']} functional checks, including fallback, navigation and lifecycle."],
 ['Assets',f"{tests['handoff']} isolated handoff and {tests['preservation']} recovery tests."],
 ['Placement',f"{tests['placement']} prior cases plus six intentional failures on new geometry."],
 ['Image verification','12 poses across ten sources, two wide views and 16 timed frames.'],
 ['Source control','Independent checkout at 6484efa plus local work. No push or publication.']],[141,389],y)
y=heading('Offline reference and protected inputs',y)
y=para('The r2 file preserves 56 packed image digests. Its transforms match a fresh lamp correction. The 3C source remains unchanged. The first draft saved only 55 images. It is outside the handoff catalog. All 3E Cycles references use r2. The earlier offline references retain the projecting lamp.',y)
y=para(PRESERVE,y+12)
highlight('Keep the Git revision and asset handoff in step. The existing approved files and separate milestone archives still matter. This review made no new cloud baseline.',y+17)

y=page(27,'Recommendation','Where to take the work next',
    'Conditionally approve the visual direction. The fireside is ready for extended viewing trials. The wider café still needs material and hardware qualification.')
y=cap('C    /    View from the opposite seat. The earlier bookcases across the room remain visible.',picture('COther',y,height=213))
y=heading('How close is the browser?',y)
y=para('The chair, walnut, rug and reading objects now form a coherent foreground on foot and when seated. The largest gaps are reflected colour, dark rug and stair panels, foliage and the older room beyond the study. The flame silhouette is richer, but still planar from the side.',y)
y=heading('Real time or a rendered film?',y+14)
y=para('Real time merits a long-duration ambience trial. It supports free movement and an immediate change of seat. A fixed offline render would still offer more convincing bounce light, soft penumbrae, detailed reflections and a more volumetric flame. No video or audio was added.',y)
y=heading('Before converting another zone',y+14)
y=para('Reuse the compressed textures, placement masks and support checks one zone at a time. Reduce the trim budget, profile shader startup and verify a second GPU before deciding on more rooms or a default change.',y)

c.save()
proof=pdf.PdfDocument(dest)
assert len(proof)==27
pages=[]
for i,p in enumerate(proof):
    assert tuple(p.get_size())==(612,792),(i+1,p.get_size())
    text=p.get_textpage().get_text_bounded()
    assert 'PHASE 2B.3E AUDIT' in text and 'TECHNICAL REVIEW' in text
    assert f'{i+1:02d} / 27' in ' '.join(text.split()),(i+1,text[-90:])
    pages.append(len(text))
    p.render(scale=1.3).to_pil().save(T/f'page-{i+1:02d}.png')
(T/'audit-check.json').write_text(json.dumps(dict(file=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
    pages=len(pages),textLengths=pages,dimensions='US Letter, portrait (612 x 792 pt)',rasterized=len(pages)),indent=2)+'\n','utf8')
print(dest,pages)
