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
E=R/'artifacts/phase2b3d'
T=Path(sys.argv[1]).resolve()
T.mkdir(exist_ok=False,parents=True)
dest=T/'Winter-Cafe-Technical-Audit-Phase-2B.3D.pdf'
def read(key):
    return json.loads((E/key).read_text(encoding='utf8'))
summary=read('study/comparison.json')
rows=summary['results']
checks=read('verification.json')
rendered=read('reference/renders.json')
material=read('material-probe.json')
edition=read('working-edition.json')
inventory=json.loads((R/'public/assets/hearth/phase2b3d/v1/inventory.json').read_text())
assert rendered['masterSHA256']==inventory['master']==edition['approvedSource']
renders={}
for key,stem in zip('ABCX',['original/A','study/B','study/C','reference/Cycles']):
    frames=read(stem+'-capture.json')['views'] if key!='X' else rendered['cameras']
    for view in ['D','A','Walk']:
        fn=stem+'-'+view+'.png'
        assert hashlib.sha256((E/fn).read_bytes()).hexdigest()==frames[view]['sha256']
        renders[key+view]=dict(filename=fn)
fonts=Path(os.environ.get('WINDIR',''))/'Fonts'
sans,bold,serif='Helvetica','Helvetica-Bold','Times-Roman'
if all((fonts/f).is_file() for f in ('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
    sans,bold,serif='Segoe','SegoeBold','Georgia'
    for label,f in zip((sans,bold,serif),('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
        pdfmetrics.registerFont(TTFont(label,str(fonts/f)))
pine='#173f37';body='#203832';grey='#47605b';ochre='#93532b'
X=41;W=530;H=792
c=Canvas(str(dest),pagesize=(612,H),pageCompression=1,invariant=1)
c.setTitle('Winter Café / Phase 2B.3D / Real-time browser integration')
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
    face('PHASE 2B.3D AUDIT     /     31 DEC 2026',35,8.9,x=571,right=True)
    rule(48)
    face(f'{i:02d}    /    '+rubric.upper(),73,9,bold,ochre)
    face(title,108,28.5,serif)
    rule(752)
    face('AMBIENCE GENERATOR    /    TECHNICAL REVIEW',770,8.7)
    face(f'{i:02d}    /    10',770,8.7,x=571,right=True)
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

def four(v,y):
    y=pair('A'+v,'B'+v,'<b>A</b>   Browser · Phase 2B.2','<b>B</b>   Browser · Geometry and PBR',y)
    return pair('C'+v,'X'+v,'<b>C</b>   Browser · Geometry, PBR and bake','<b>Reference</b>   Blender Cycles · Phase 2B.3C',y)

def mb(v):
    return f'{v/1048576:.2f}'
def m(k):
    return rows[k+'-D']

a,b,d=m('A'),m('B'),m('C')
red=100*(1-18362/220288)
y=page(1,'Executive summary','The fireside in real time',
       'One armchair and a fitted bookcase test how much of the authored café can survive a walk through the browser scene.')
y=cap('Browser C  /  Camera D at 1440 × 900. The original limestone fireplace, coffee table and direct firelight remain in place.',picture('CD',y))
y=heading('A controlled replacement',y)
y=para(f'Two indexed meshes replace 246 visible instances. The study keeps the upholstered profile, 83 book placements, globe and shelf lamp with {red:.1f}% fewer triangles than the selected Blender objects. The new files add {mb(1649229)} MiB to the browser download with the bake enabled.',y)
y=highlight(f'<b>Decision  /  Revise before expanding.</b> The baked study averaged {d["fps"]:.2f} FPS at the seat on this workstation. Texture residency and occasional long frames still need attention. Keep the 2B.2 room as the default.',y+13)
para('The study is local and reversible. Cycles remains the artistic reference. No full-room conversion or publication took place.',y,mode='small')

y=page(2,'Visual comparison     /     camera D','From the armchair',
       'The fireplace anchors all four views. Follow the far arm of the chair up to the book spines and the shaded shelf lamp.')
y=four('D',y)
y=heading('Read the silhouette first',y)
y=para('The curved back and rolled piping replace the square green chair. The new books break up the repeated shelf rhythm. C darkens the cushion junctions and grounds the ferrules on the rug. The chair crop averages 118 on an 8-bit luma scale, versus 122 in B and 102 in Cycles.',y)
para('The unconverted floor, neighboring shelf and table still reflect the brighter browser lighting. The offline image includes the complete 3C environment and its different light transport.',y+8,mode='small')

y=page(3,'Visual comparison     /     walking inspection','At walking height',
       'A collision-checked approach places the eye 1.66 metres above the floor. This angle exposes the chair shell and the front of the fitted bay.')
y=four('Walk',y)
y=heading('Where the approximation shows',y)
y=para('The frame keeps the sloped arms, splayed feet, horizontal book stacks, turned meridian and brass strips. The lamp uses a small emission map. Local spill is baked into the bay. The ledge has no new collision volume. Check clearance at close range.',y)
para('The fabric lacks the full grazing sheen of the offline material. Foil and curved bindings retain contrast at this distance, but very small type and the supporting page edges soften in the mip chain.',y+8,mode='small')

y=page(4,'Visual comparison     /     camera A','From the entrance',
       'This long view tests continuity. Most of the frame should stay familiar as the visitor looks down the central aisle.')
y=four('A',y)
y=heading('Keep the comparison local',y)
y=para('Look for the pale chair at the far end of the room. The nearby furniture, espresso counter, gallery and windows retain their browser versions in A, B and C. Broader differences against Cycles are outside this experiment.',y)
y=para('All twelve comparison PNGs are 1440 × 900. Browser stills use reduced motion. The offline images use the verified 3C master, the original A and D cameras and a temporary copy of the measured walking pose.',y+8,mode='small')

y=page(5,'Asset conversion','What survives the reduction',
       'Shape comes from the approved geometry. The surface atlas carries the smaller details that can disappear safely from the mesh.')
y=table([['Asset','Source tris','Web tris','Reduction','Web vertices'],
         ['Upholstery and feet','81,640','11,856','85.5%','6,775'],
         ['Bay and contents','138,648','6,506','95.3%','8,158'],
         ['Total','220,288','18,362','91.7%','14,933']],[144,100,88,90,108],y)
y=pair('pilot/C-Walk.png','CWalk','First pass · Open side and oversized check','Reviewed mesh · Closed shell and finer weave',y,164,(642,405,1114,800))
y=heading('Preserve the form at its seams',y)
y=para('The chair uses a lower sampling density on the original surface grids. The curved shell keeps 80 longitudinal spans. A tangent-space normal transfer recovers smaller folds. The preview exposed reversed faces, visible from the aisle, and an overemphasized textile pattern. Both were corrected before timing.',y)
y=heading('Spend geometry on the profile',y+12)
y=para('The bookcase keeps individual binding transforms and shared jackets. Rolled spines, beveled fronts, lamp and globe retain depth. Raised bands, tooling, map lines and lamp seams become texture detail. One material serves two independently culled batches.',y)
para('Source counts include evaluated bevels across 147 placements. The browser replaces 4,860 procedural triangles for a net addition of 13,502. Other instanced batches stay shared.',y+9,mode='small')

y=page(6,'Lighting and surface detail','A separate layer of light',
       'The comparison holds geometry and reflectance fixed. Only the second UV set and the existing rug receiver supply the extra shading in C.')
y=pair('BWalk','CWalk','B  /  Standard room fill','C  /  Baked visibility and local spill',y,170,(448,143,823,431))
y=heading('One local diffuse bounce',y)
y=para('For each of 272,471 shaded texels, 64 cosine-weighted rays sample the dense source meshes, rug, chimney and rear wall proxies. A fixed room field and the first surface hit approximate the bounce. The lamp and concealed strips use separate visibility tests. Bay crop luma at walking height drops from 69 in B to 63 in C. Cycles reads 49.',y)
y=table([['Texture','Resolution','Use in the renderer'],
         ['Base color, normal','2 × 2048 × 1024','sRGB dye and grain, linear normal detail'],
         ['Material, emission','2 × 1024 × 512','Roughness, metalness and parchment'],
         ['UV1 light atlas','768 × 768','RGB irradiance and alpha visibility'],
         ['Rug contact','192 × 192','Opacity at the legs and under the seat']],[140,118,272],y+13)
y=para('The light atlas replaces hemisphere diffuse on the two meshes. Visibility attenuates environment fill. The fireplace remains live. The standard direct lights, shadow maps and reflections continue to respond in real time.',y)
para('The 1,144 light charts have three-pixel gutters. The contact mask reuses a single plane. Low mip levels and grazing angles still merit review on smaller displays.',y+8,mode='small')

y=page(7,'Hardware measurements','Frame pacing',
       'Each row covers three one-minute trials at 1440 × 900, Balanced quality and a 60 FPS limit. Walking uses live collision and a repeated aisle route.')
perf=[['Run','FPS','Median','p95','p99','Worst','>20','>33.3']]
for label,view in [('D','Seat'),('Walk','Walk')]:
    for variant in 'ABC':
        r=rows[variant+'-'+label]
        perf.append([variant+' · '+view,f'{r["fps"]:.2f}',*[f'{r[k]:.1f}' for k in ['median','p95','p99','max']],r['over20'],r['over33']])
y=table(perf,[81,60,72,59,59,70,59,70],y)
y=para('Frame intervals are in milliseconds. FPS is the mean of runs. Median, p95 and p99 are medians of the three run statistics. Worst is the largest single gap. The two right columns count all threshold crossings.',y,mode='small')
y=heading('What the tail reveals',y+12)
gr=material['gaps']
tot=sum(q['events'] for q in gr.values())
stalls=sum(q['precedingSubmissionOver20'] for q in gr.values())
y=para(f'Across the 18 primary trials, {stalls} of {tot} gaps above 33.3 ms followed a submission over 20 ms. These timings include driver waits. The first A and B walks each paused for about 541 ms after a short submission. Neither pause is explained by the usual GPU duration alone.',y)
y=para('B walking p99 reached '+', '.join(f'{v:.1f}' for v in gr['B-Walk']['p99'])+' ms across runs. The corresponding C values were '+', '.join(f'{v:.1f}' for v in gr['C-Walk']['p99'])+' ms. The historical 2B.2 tail remains a monitoring concern. Repeated gaps rule out a guarantee of smooth delivery.',y+8)
y=heading('Test conditions',y+12)
y=para('Windows  /  Core Ultra 9 185H  /  Intel Arc integrated graphics  /  ANGLE D3D11. Chromium '+summary['browser']+' ran with a real window on an invisible desktop. DPR 1. The 180-draw warm-up precedes each timer. Separate headless tests cover correctness.',y)
para('A ran before the visual change. B and C reverse order in round two. Background scheduling and driver caches can affect small differences.',y+8,mode='small')

y=page(8,'Transfer and memory','The cost of the experiment',
       'The chair and bay share one material. Download compression saves bandwidth. The browser still expands the textures before drawing.')
budget=[['Camera D','A · Original','B · Geometry','C · Baked']]
for title,key,fmt in [('Draw calls','calls',',.0f'),('Drawn triangles','triangles',',.0f'),
                      ('Texture counter','textures',',.0f'),('Estimated MiB','textureBytes','.2f'),
                      ('Asset MiB','assetBytes','.2f'),('Total transfer MiB','transferBytes','.2f'),
                      ('Ready draw, s','ready','.2f'),('GPU median, ms','gpuMedian','.2f'),('Walking GPU, ms','gpuMedian','.2f')]:
    vals=[rows[k+('-Walk' if title.startswith('Walking') else '-D')][key] for k in 'ABC']
    divisor=1048576 if title.endswith('MiB') else 1000 if key=='ready' else 1
    budget.append([title]+[format(x/divisor,fmt) for x in vals])
y=table(budget,[166,118,123,123],y)
y=para('Fresh contexts on a local preview server. Ready means the first draw after asset settlement with Chromium already running. The first captured page also paid for initialization. Disk and shader caches were not cleared. Texture memory estimates count unique RGBA8 uploads with mips, excluding render targets and driver overhead.',y,mode='small')
y=heading('Separate the costs',y+11)
y=para(f'B adds {mb(1266324)} MiB in a GLB. C adds {mb(382905)} MiB in two PNGs. The added residency estimate is {mb(b["textureBytes"]-a["textureBytes"])} MiB for the material atlas plus {mb(d["textureBytes"]-b["textureBytes"])} MiB for the bake. No new light or draw is needed for C.',y)
y=para(f'In three additional 15-second pairs at D, the loaded geometry with constant finishes took {material["G"]["median"]:.2f} ms of GPU time. With PBR maps it took {material["B"]["median"]:.2f} ms. The full-frame change was {material["delta"]:+.2f} ms. The lighting change in the main runs was {d["gpuMedian"]-b["gpuMedian"]:+.2f} ms.',y+8)
para('WebGL elapsed queries surround the whole render. Small signed differences may come from normal run variation. The geometry-only condition still fetches the model.',y+8,mode='small')

y=page(9,'Regression and preservation','What stayed in place',
       'The original fireplace, all six camera definitions and the collision world remain authoritative. The study changes only the two visual replacements.')
y=table([['Check','Evidence'],
         ['Application','Strict TypeScript and production build passed. '+str(checks['unit'])+' unit and '+str(checks['browser'])+' browser tests passed.'],
         ['Navigation','Entrance to window, ascent to the gallery, descent to D. Seated suspend, resume and standing passed in B and C.'],
         ['Visibility','Failed model and light maps retain both original pieces. The approved fireplace remains active. Re-entry and teardown passed.'],
         ['Alignment','All 79 collider records matched. The four original D landmarks stay within 0.56 px in all three browser views.'],
         ['Preservation','Seven preservation and 23 handoff tests passed. Deep verification reopened the source masters and checked dependencies.'],
         ['Working edition',f'Two reduced meshes and {len(edition["images"])} packed images reopened in Blender. The model, lighting and contact masks match the independently rebuilt files.']],[142,388],y)
y=heading('Source and handoff boundary',y)
y=para('The approved 3B and 3C masters retain their hashes and 46 and 56 packed images respectively. The 3C scene supplies the placements. The source plates use project lettering and the existing CC0 walnut and wool sets. No new artwork was obtained externally.',y)
y=para('The checkout began at 099f7f4 on main, even with its cached upstream. Uncommitted 3C work and the absence of an accepted exchange baseline predate this study. No upstream update, Git publication, asset send or baseline creation took place.',y+9)
y=highlight('Keep the working edition outside OneDrive. A transfer needs the new Git files and a verified asset handoff. The local integrity check does not establish cloud delivery.',y+13)

y=page(10,'Recommendation','Revise before expanding',
       'Retain the capture and conversion workflow. Make a broader rollout conditional on a smaller texture budget, more stable walking intervals and a second device.')
y=pair('CWalk','XWalk','Browser C · Local contact and warm spill','Cycles · Full bounce and surrounding finishes',y,154,(483,8,1098,734))
y=heading('01    Keep the reversible boundary',y)
y=para('The authored outline reads well from the seat and the aisle. Keep the default room intact and qualify each future replacement against its camera, collider and failure cases. Continue using full-quality offline work as a separate reference for fixed seats.',y)
y=heading('02    Share the expensive surfaces',y+13)
y=para('Do not multiply a dedicated atlas by the number of bookcases. Share the bindings and wood across bays. Test GPU block compression and smaller emission maps. Compare a simplified distant shelf against the entrance image before introducing another level of detail.',y)
y=heading('03    Repeat on both computers',y+13)
y=para('Repeat the same route under controlled power and temperature with matched display settings. Trace the longest gaps, monitor texture residency, and test device loss. Keep the 20 ms p99 and 33.3 ms gap flags visible alongside the 60 FPS target.',y)
y=highlight('Inspect the local preview on port 4173. Use the root URL for A, /?hearth=geometry for B and /?hearth=baked for C. The offline divider in artifacts/phase2b3d/compare.html includes all twelve full-size images.',y+15)
c.save()
proof=pdf.PdfDocument(dest)
assert len(proof)==10
pages=[]
for i,p in enumerate(proof):
    assert tuple(p.get_size())==(612,792)
    text=p.get_textpage().get_text_bounded()
    assert 'PHASE 2B.3D AUDIT' in text and 'TECHNICAL REVIEW' in text
    pages.append(len(text))
    p.render(scale=1.3).to_pil().save(T/f'page-{i+1:02d}.png')
(T/'audit-check.json').write_text(json.dumps(dict(file=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
    pages=len(pages),textLengths=pages,dimensions=[612,792],rasterized=len(pages)),indent=2)+'\n','utf8')
print(dest,pages)
