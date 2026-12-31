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
E=R/'artifacts/phase2b3c'
T=Path(sys.argv[1]).resolve()
T.mkdir(exist_ok=True,parents=True)
dest=T/'Winter-Cafe-Technical-Audit-Phase-2B.3C.pdf'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
qa=read('master-check.json')
report=read('final.json')
renders=report['views']
plan=read('handoff-readiness.json')
assert read('rebuild-check.json')['geometry']==qa['geometry']
assert set(renders)==set('ACF')|{'Pastry','Machine','Station','Stool'}
assert report['source']==qa['sha256']
for k,r in renders.items():
    f=E/r['filename']
    assert Image.open(f).size==tuple(r['resolution'])
    raw=f.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==r['sha256'] and raw[24]==16
fonts=Path(os.environ.get('WINDIR',''))/'Fonts'
sans,bold,serif='Helvetica','Helvetica-Bold','Times-Roman'
if all((fonts/f).is_file() for f in ('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
    sans,bold,serif='Segoe','SegoeBold','Georgia'
    for label,f in zip((sans,bold,serif),('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
        pdfmetrics.registerFont(TTFont(label,str(fonts/f)))
pine='#173f37';body='#203832';grey='#47605b';ochre='#93532b'
X=41;W=530;H=792
c=Canvas(str(dest),pagesize=(612,H),pageCompression=1,invariant=1)
c.setTitle('Winter Café / Phase 2B.3C / Espresso bar and hospitality')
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
    face('PHASE 2B.3C AUDIT     /     31 DEC 2026',35,8.9,x=571,right=True)
    rule(48)
    face(f'{i:02d}    /    '+rubric.upper(),73,9,bold,ochre)
    face(title,108,28.5,serif)
    rule(752)
    face('AMBIENCE GENERATOR    /    TECHNICAL REVIEW',770,8.7)
    face(f'{i:02d}    /    10',770,8.7,x=571,right=True)
    return para(intro,122,mode='lead')+15
def picture(key,y,x=X,width=W,height=None):
    p=(E/renders[key]['filename'] if key in renders else E/key)
    with Image.open(p) as im:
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


y=page(1,'Executive summary','Coffee at the west counter',
    'At the window end of the bar, a grinder stands beside the tamping mat. The next steps take the barista past three group heads to a row of milk pitchers.')
y=cap('Camera F / Diagonal view, 1600 × 1000. The new serving counter runs under the west windows.',picture('F',y))
y=heading('What changed',y)
y=para('A low pastry case, dark stone and panelled doors give the guest side a quieter profile. Behind them, walnut shelves hold the tools and supplies for espresso, tea and hand brewing.',y)
y=heading('What stayed fixed',y+13)
y=para('The room, stools, seating, original lights and all existing camera poses carry over from 2B.3B. The Three.js application still uses the Phase 2B.2 artwork.',y)
highlight('The packed edition opens in Blender 5.3.1. An independent local rebuild matched the new geometry and placements. Cloud transfer remains pending.',y+14)

y=page(2,'Entrance comparison','The same walk to the fire',
    'From the entrance, look along the left edge of the picture. A line of warm glass replaces the single bell jar. The fireplace remains the end of the aisle.')
for k,caption in [('../phase2b3b/cycles-A-1920x1080.png','Phase 2B.3B / Timber counter, tall bell jar and simplified espresso machine.'),
                  ('A','Phase 2B.3C / The case ends before the flowers. Both views use A at 1920 × 1080.')]:
    y=cap(caption,picture(k,y,x=85,width=442),x=85,width=442)

y=page(3,'Espresso machine','Three groups under one rail',
    'The machine faces into the room. A row of warm cups sits above a brushed panel, with a pressure gauge at each end of the controls.')
y=cap('Machine study / The service-side camera clears the pastry case. The coffee in the middle cup marks the height below the split spout.',picture('Machine',y))
y=heading('Metal, enamel and walnut',y)
y=para('The one-metre housing has radiused green cheeks and a narrow brass reveal. Fine directional marks spread the highlights on the fascia. Polished collars, tap rims and wands catch smaller, sharper reflections.',y)
y=heading('Details at hand height',y+13)
para('Each bayonet has two spouts and a turned wooden grip. The controls share one selector mesh. The drain is built from 64 linked strips, each pierced by 15 openings.',y)

y=page(4,'Preparation','The working side of the bar',
    'There is a place for the hot kettle at the left, a clear run from weighing to extraction and room for steaming milk on the right.')
y=cap('Station study / The 4.70 m back counter, seen over the guest counter. The shelf lighting follows the cabinet bays.',picture('Station',y))
y=table([['Station','Equipment and placement'],
    ['Hand brew','A gooseneck kettle and filter cone sit near two sealed jars and labelled stock.'],
    ['Dose and tamp','Two transparent hoppers have different fill levels. A scale, knock box and mat sit within reach of the portafilters.'],
    ['Extract and finish','Twin wands flank the three groups. Three steel pitchers and a folded cloth occupy the far end.'],
    ['Restock','Tea tins, coffee bags, saucers and nested cups occupy the two shelves above.']],[128,402],y+2)
para('The counters keep their original edges and top elevations. The narrow service aisle is inherited. This visual study makes no claim about commercial fit-out compliance.',y,mode='small')

y=page(5,'Pâtisserie','Two shelves behind glass',
    'The lower trays hold butter croissants and pain au chocolat. Above them, berries and dark chocolate break the rhythm of the white plates.')
y=cap('Pastry study / Six-millimetre front, side and top panes surround an open service back. The upper deck is seven millimetres thick.',picture('Pastry',y))
y=heading('What is handmade',y)
y=para('The chocolate rolls have rolled ends, dark batons and irregular strips of crust. Layers of almond sponge, cream and glaze form each opéra. A fluted shell holds custard and berries on the neighbouring plates.',y)
y=heading('What is reused',y+12)
para('Seven rotated and scaled croissants share the approved Poly Haven scan by Dario Barresi and Greg Zaal, released under CC0. Small variations in the rolls and tarts still repeat at close range.',y)

y=page(6,'Hospitality','A seat at the counter',
    'At seated eye height, the edge of the case frames the controls. The menu is close enough to read while waiting for a drink.')
y=cap('Stool study / Eye height 1.555 m. This camera stands at the existing second stool from the south and adds no playable seat.',picture('Stool',y))
y=heading('A small amount of print',y)
y=para('The menu and two coffee origins carry the L’hiver name. Georgia and Segoe UI echo the site typography. Ten packed raster plates cover the menu, two labels, a wall sign, four pastry tickets and two dials.',y)
y=heading('Stone and cabinet work',y+12)
y=para('The 43 mm veined stone sits on a walnut edge above charcoal doors. Recessed fields, an applied bead and narrow brass pulls cast small shadows under the lip.',y)
highlight('The printed prices and origins are fictional props. The equipment is an original, unbranded design.',y+14)

y=page(7,'Mezzanine','A warmer edge to the windows',
    'At Camera C, the gallery rail interrupts the view of the machine. The shelf lights and the pastry case still mark the bar against the blue street.')
y=cap('Camera C / Gallery, 1600 × 1000. The original book, cup, green lamp and rail retain their positions.',picture('C',y))
y=heading('Where the extra light goes',y)
y=para('Twelve short shelf lights follow the four bays. Two light the group heads, two graze the pastry trays and one catches the grinders. All 122 inherited light records and the original AgX setting match 3B.',y)
y=heading('What the glass can show',y+13)
y=para('The solid panes use a 1.51 refractive index. Transparent shadow rays reduce noise under the glass. The reflected room and transmitted light remain visible, with an approximation for caustics.',y)
para('For a clearer view of the equipment and its relation to the hearth, return to Camera F on page 1.',y+12,mode='small')

y=page(8,'Visual quality control','Three rounds of studies',
    'The first frame established the machine. Adding the glass case exposed a blocked sightline that was invisible in the equipment study.')
def pair(left,right,y):
    picture(left,y,width=259,height=158)
    picture(right,y,x=312,width=259,height=158)
    return y+158
y=cap('Rounds 1 and 2 / An outer selector met the gauge. Separating the controls helped, but the new case then obscured the lower half of the machine.',pair('review/first/Machine.png','review/second/Machine.png',y))
y=cap('Rounds 2 and 3 / Reducing the strip power from 2.14 W to 1.18 W per shelf and breaking up the rows brought back the darker crusts and the spaces between pastries.',pair('review/second/Pastry.png','review/third/Pastry.png',y))
y=heading('Adjusting the studies',y+1)
y=para('Moving the machine camera into the service aisle cleared the rail. Raising the workstation view brought both ends into the same frame. The final machine lens leaves a little more room around the tray.',y)
para('The room cameras stayed fixed throughout. The saved study images document earlier designs. Running the construction scripts again produces the final design.',y+11,mode='small')

y=page(9,'Geometry and rendering','What the checks establish',
    'The comparison evaluated all 14,269 inherited mesh objects. The 154 superseded bar pieces remain in the new file with their visibility turned off.')
rows=[['Assembly','Placements','Meshes','Materials','Triangles']]
for label,group in zip(['Cabinetry and stone','Back shelves','Espresso machine','Preparation','Tableware','Glass case','Pastries','Combined bar'],[qa['groups'][key] for key in sorted(qa['groups'])[:7]]+[qa['bar']]):
    rows.append([label,*[f'{group[k]:,}' for k in ('placements','meshes','materials','placedTriangles')]])
y=table(rows,[164,87,72,83,124],y)
y=para('Shared meshes and materials count once in the combined row. With instances expanded, the visible room rises from 3,186,311 to 4,954,241 triangles. The bar alone has 560,206 triangles before placement.',y,mode='small')
y=heading('Cameras and supports',y+12)
y=para('All 13 existing cameras retained their poses. The largest A–F matrix difference against the saved Three.js exports was 0.000000194. Checks also sampled 67 support contacts. They cannot rule out every small intersection.',y)
y=heading('Cycles output',y+12)
y=para('Intel Arc graphics rendered seven denoised 16-bit stills through oneAPI. The machine and display used a 48-sample limit. The other five views used 32. Fine reflections retain some noise.',y)
highlight('For a browser prototype, start near 100,000 placed triangles. Bake the beans, drain holes, pastry crumbs and panel detail. Measure on the target GPU before adopting a budget.',y+11)

y=page(10,'Asset handoff','Reopening the right edition',
    'Keep the packed scene and its source plates together. A new computer needs both the Git source and the separately preserved artwork.')
y=table([['Resource','Location or result'],
    ['Working master','blender/authored/phase2b3c/Winter-Cafe-2B3C.blend'],
    ['Reproduction','blender/phase2b3c/README.md and comptoir.py'],
    ['Source and rights','artifacts/phase2b3c/asset-manifest.v1.json'],
    ['Reopen check','56 decoded packed images, no open dependencies or linked libraries.'],
    ['Local rebuild','29 fields matched. File size and the serialized SHA-256 differed. Use the protected master for exact recovery.'],
    ['Transfer plan','11 new protected objects total 110,708,483 bytes. With no visible shared baseline, the full set needs 1,242,590,605 bytes.']],[132,398],y)
y=heading('Switching computers',y)
y=para('The local integrity check passed for 123 files. The dry run stopped because source changes are uncommitted. Review and publish the matching source separately before sending. Confirm the exchange history on both machines first.',y)
y=heading('Independent recovery',y+12)
y=para('Use the versioned local milestone package and its separate SHA-256 receipt. Verify every member in isolation before restoring. Preserve the previous masters and archives. HANDOFF.md covers the two-computer procedure.',y)
y=highlight('The workstation did not publish to OneDrive or GitHub. A second device, cloud delivery and real-time performance of this new bar remain untested.',y+15)
para('The visual guide was the approved 3B room and its existing project records. No new reference attachment was available for this review.',y,mode='small')
c.save()
proof=pdf.PdfDocument(dest)
assert len(proof)==10
pages=[]
for i,p in enumerate(proof):
    assert tuple(p.get_size())==(612,792)
    text=p.get_textpage().get_text_bounded()
    assert 'PHASE 2B.3C AUDIT' in text and 'TECHNICAL REVIEW' in text
    pages.append(len(text))
    p.render(scale=1.3).to_pil().save(T/f'page-{i+1:02d}.png')
(T/'audit-check.json').write_text(json.dumps(dict(file=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
    pages=len(pages),textLengths=pages,dimensions=[612,792],rasterized=len(pages)),indent=2)+'\n','utf8')
print(dest,pages)
