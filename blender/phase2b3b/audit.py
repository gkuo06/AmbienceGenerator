"""Rebuild the illustrated review from measured evidence, then proof every page."""
from pathlib import Path
from io import BytesIO
import hashlib, json, sys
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
E=R/'artifacts/phase2b3b'
T=R/'tmp/pdfs/3b'
T.mkdir(exist_ok=True,parents=True)
dest=R/'output/pdf/Winter-Cafe-Technical-Audit-Phase-2B.3B.pdf'
dest.parent.mkdir(exist_ok=True,parents=True)
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
qa=read('master-check.json')
report=read('final.json')
renders=report['views']
comparison=read('comparison.json')
rebuild=read('rebuild-check.json')
assert rebuild['geometry']==qa['authoredDigest']
for key,r in renders.items():
    f=E/r['file']
    assert Image.open(f).size==tuple(r['resolution'])
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
    assert f.read_bytes()[24]==16
assert len(renders)==9
# Keep the established audit hierarchy. A portable base-font fallback permits review off Windows.
fonts=Path('C:/Windows/Fonts')
sans,bold,serif='Helvetica','Helvetica-Bold','Times-Roman'
if all((fonts/f).is_file() for f in ('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
    sans,bold,serif='Segoe','SegoeBold','Georgia'
    for label,f in zip((sans,bold,serif),('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
        pdfmetrics.registerFont(TTFont(label,str(fonts/f)))
pine='#173f37';body='#203832';grey='#47605b';ochre='#93532b'
X=41;W=530;H=792
c=Canvas(str(dest),pagesize=(612,H),pageCompression=1,invariant=1)
c.setTitle('Winter Café / Phase 2B.3B / Furniture and environmental realism')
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
    face('PHASE 2B.3B AUDIT     /     29 DEC 2026',35,8.9,x=571,right=True)
    rule(48)
    face(f'{i:02d}    /    '+rubric.upper(),73,9,bold,ochre)
    face(title,108,28.5,serif)
    rule(752)
    face('AMBIENCE GENERATOR    /    TECHNICAL REVIEW',770,8.7)
    face(f'{i:02d}    /    10',770,8.7,x=571,right=True)
    return para(intro,122,mode='lead')+15
def picture(key,y,x=X,width=W,height=None):
    p=(E/renders[key]['file'] if key in renders else E/key)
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

y=page(1,'Executive summary','Furniture and the lived-in café',
       'A reader can set down a book, pull a chair closer to the fire and leave a cup beside a pencil. Those small relationships guided the new scene.')
y=cap('Camera A   /   Entrance, 1920 × 1080. The new chair backs frame a clear view of the fire.',picture('A',y))
y=heading('What changed',y)
y=para('Two upholstered chairs replace the square green pair. Twenty-four walnut chairs, four stools and nine tables share a family of curved profiles. On ten bookcases, horizontal stacks and small objects interrupt the rows of spines. The gallery reader now has a marked place at the table.',y)
y=heading('What stayed fixed',y+15)
y=para('All six café cameras, the lighting rig and the architecture carry over from 2B.3A. A separate packed Blender file holds the new work. The playable Three.js café remains at 2B.2.',y)
highlight('The independent rebuild matched the authored geometry and placements. Both runs used Blender 5.3.1 on the same computer.',y+16)

y=page(2,'Entrance comparison','The view down the aisle',
    'The reference places low curved chairs around a clear axis to the fireplace. The new silhouettes follow that arrangement within the approved room.')
y=cap('Phase 2B.3A   /   The chair hoops and rows of books form strong horizontal bands.',picture('../phase2b3a/cycles-A-1920x1080.png',y,width=418,x=97),x=97,width=418)
y=cap('Phase 2B.3B   /   Curved backs, flowers and spaces between books vary those bands.',picture('A',y,width=418,x=97),x=97,width=418)
para('Both frames use the full 16:9 gate. The supplied illustration shows more street frontage and a taller chimney breast. The original window layout and camera height explain the difference.',y+1,x=97,width=418,mode='small')

y=page(3,'Hearth comparison','A softer edge beside the fire',
       'The opposite chair now curves down toward the reader. Piping catches the window light along the upper edge, keeping the silhouette visible in shadow.')
y=cap('Camera D   /   Phase 2B.3B, 1440 × 900. The sign, both brass finials and the coffee remain in view.',picture('D',y))
picture('../phase2b3a/cycles-D-1440x900.png',y,width=251)
cap('Phase 2B.3A   /   Same sensor and camera pose.',y+157,width=252)
z=heading('Reading the foreground',y,x=310)
z=para('The former square arms hid the curve of the seat. A continuous upholstered shell and separate cushion now meet above splayed walnut legs.',z,x=310,width=261)
para('The cup keeps its original position. A turned rim, fine brass bead and folded spectacles give the table a sense of scale.',z+9,x=310,width=261)

y=page(4,'Construction','Soft upholstery and bent walnut',
       'The lounge chairs take their shape from a continuous back and two low arms. The café chairs use a thinner curved back above a dished seat.')
lower=cap('Hearth   /   The welt follows the rolled edge.',picture('Lounge',y,width=323,x=X),width=323)
z=heading('The lounge chair',y,x=379)
z=para('Two variations in muted olive and barley use a photographed wool weave. The material combines color, roughness, OpenGL normals and a soft grazing sheen.',z,x=379,width=192)
end=para('An asymmetric depression, small edge folds and separate piping suggest the compression of the filling. The profile remains fixed.',z+12,x=379,width=192)
assert end<lower
y=lower
picture('Bentwood',y,width=312,x=259)
z=heading('The café chair',y)
z=para('The back bends around the sitter. Tapered uprights meet the seat through a curved rail. Brass pins and dark foot pads finish the joints.',z,width=199)
para('Five chair meshes vary the timber finish across the hall and gallery. Small rotations leave the centers fixed.',z+12,width=199)
cap('Joinery   /   The rear stretcher connects the splayed legs below the seat.',y+234)

y=page(5,'Library','Space between the books',
       'Ten original cases hold 48 reusable binding designs. Changing their widths, heights and depth reveals the cabinet backs and the light on the shelves.')
y=cap('Right of the hearth   /   Horizontal stacks share a shelf with a small framed print from the existing art collection.',picture('Library',y,height=271))
picture('Folio',y,width=252)
cap('Detail   /   The globe carries a fictional chart.',y+189,width=260)
z=heading('Binding and display',y,x=311)
z=para('Of 1,321 volumes, 55 lean and 78 lie flat. Curved spines carry original French titles, gilt lines and raised bands. The seeded palette alternates calf, linen and paper.',z,x=311,width=260)
para('A brass meridian, stepped bookends, a bronze swan, glazed vases and trailing greenery occupy selected gaps. A small set of titles recurs across the room.',z+9,x=311,width=260)

y=page(6,'Mezzanine','The reader’s table',
       'Camera C looks across the gallery rail toward the espresso bar. The near cup, open book and lamp form a small pool of activity above the hall.')
y=cap('Camera C   /   1600 × 1000. The original camera looks past the green shade and through the west windows.',picture('C',y))
y=heading('Room for a second reader',y)
y=para('The open spread curves up from its binding. Separate leaf edges and two pages of original text hold up at close range. A pencil and folded glasses sit clear of the brass lamp base. The far cup leaves room at the opposing chair.',y)
highlight('The snowy intersection remains the 2B.3A exterior. The dark window frames and cool glass still surround a simplified streetscape.',y+16)

y=page(7,'Service and foliage','A different pause at every table',
       'The hall pairs breakfast and reading settings. A journal, berry tart or half-finished chapter gives each table a different purpose.')
picture('Cafe',y,width=260)
picture('Reading',y,x=311,width=260)
y=cap('Left   /   A croissant and open book near the entrance.     Right   /   The gilt cover at the hearth.',y+195)
y=table([['Element','Construction and placement'],
['Porcelain','Turned cup walls, rolled rims, loop handles and recessed saucers. Dark coffee alternates with foam and a poured leaf pattern.'],
['Bakery','A scanned croissant sits beside the front place settings. A handmade berry tart and a raised bell jar distinguish the counter.'],
['Paper','The fictional volume Les heures de givre appears open on the gallery table and closed on the hearth table.'],
['Flowers','Five small bouquets use curved petal surfaces, wired stems and narrow glazed necks. Existing candle lights stay in place.'],
['Greenery','Four pots mark the edges of the room. Five sets of runners trail over the woodwork. Folded blades and translucent shading vary the leaves.']],[110,420],y)
para('At very close range, the leaf shapes, simulated foam and static flame edges still reveal their procedural construction.',y,mode='small')

y=page(8,'Visual quality control','Four rounds of inspection',
       'The entrance established the scale. Close views revealed a gap in the upholstery and stretched grain along the edge of the coffee table.')
for j,name in enumerate(['v1-D.png','v4-D.png']):picture(name,y,X+j*270,260)
y=cap('Camera D   /   The first study at left shows the oversized check. The fourth at right uses a quieter weave.',y+162.5)
y=table([['Review','Finding and revision'],
['01   Silhouette','The plaid dominated the hearth, and grain stretched around the table rim. Reduced the contrast of the fibers and unwrapped the rim separately.'],
['02   Contact','A small hole showed in the seat cushion. Some books floated above the shelf. Closing the cushion, lowering the books and fitting the uprights into the backs resolved the gaps.'],
['03   Placement','Restored the original rug support under the legs. Adjusted the open book to clear the lamp and tightened the lettering on the spines.'],
['04   Finish','Moved the spectacles inside the gallery frame. Replaced the coarse diamond motif with a finer woven field and checked the chair feet again.']],[118,412],y)
y=heading('Against the supplied reference',y)
para('The café now shares the reference’s curved chair backs, low floral arrangements and intermittent gaps in the library. The illustration still has a warmer overall cast, denser foreground seating and more intricate carving near the mantel. This pass preserves the 2B.3A light levels and architecture.',y)

y=page(9,'Rendering and verification','What the checks establish',
       'The saved edition reopened with Camera A active. The checks compare the two Blender scenes directly and use the archived Three.js matrices for A through F.')
rows=[['View','Output in pixels','Sample limit','Render time']]
for k,title in [('A','Entrance A'),('D','Hearth D'),('C','Gallery C'),('Lounge','Armchair'),('Bentwood','Bentwood'),('Cafe','Café table'),('Reading','Reading table'),('Library','Bookshelves'),('Folio','Globe and spines')]:
    item=renders[k]
    rows.append([title,'%d × %d'%tuple(item['resolution']),item['samples'],'%.1f s'%item['seconds']])
y=table(rows,[165,135,116,114],y)
y=para('Blender 5.3.1 / Cycles / OptiX / RTX 3060 Ti / 16-bit PNG. Times include rendering and saving, excluding scene construction. Adaptive sampling can finish below the limit. Other jobs on the host can affect these measurements.',y,mode='small')
y=heading('Preservation and contact',y+16)
y=para('The light and camera records match 2B.3A, including its earlier detail camera. Maximum matrix error against the six browser exports is below 0.0000002. The rig retains 104 active lights. Mesh checks cover 6,575 objects across the protected collections.',y)
y=para('The largest chair anchor or tabletop error is below 0.001 mm. The contact test checks supports and top heights. It cannot rule out every intersection among the small props.',y+9)
highlight('The new collections use 137 distinct meshes and 2,647,846 triangles counting repeat placements. These are authoring counts. No new WebGL benchmark was run.',y+15)

y=page(10,'Asset handoff','Reopening the right edition',
       'Open the packed 2B.3B scene for review. Keep the original master, the source maps and the handoff archive backed up independently of Git.')
y=table([['Resource','Location or check'],
['Working master','blender/authored/phase2b3b/Winter-Cafe-2B3B.blend. All 26 file-backed textures are packed. No external library links remain.'],
['Preserved master','The SHA-256 of Winter-Cafe-2B3A.blend still matches the earlier reopen record. The recovery file remains separate.'],
['Manifest','artifacts/phase2b3b/asset-manifest.v1.json records filenames, hashes, authors, original links and license terms.'],
['Rebuild','blender/phase2b3b/README.md describes the isolated build and transfer. The second build matched 25 recorded fields, including the geometry signature.']],[120,410],y)
y=heading('Third-party inputs',y)
y=para('Poly Haven supplies both new assets under <link href="https://polyhaven.com/license" color="#246b59"><u>CC0</u></link>. Colormass photographed <link href="https://polyhaven.com/a/wool_boucle" color="#246b59"><u>Wool Boucle</u></link> and Rico Cilliers processed it. Dario Barresi scanned the <link href="https://polyhaven.com/a/croissant" color="#246b59"><u>croissant</u></link> and Greg Zaal processed it. Attribution is voluntary. The cabinet prints reuse public-domain Monet images from the Art Institute of Chicago.',y)
y=para('The furniture, bindings, original lettering, plants, ceramics, rug design and table settings are project work. The supplied reference informed the design and stays outside the scene and archive.',y+10)
y=heading('A future browser pass',y+14)
y=para('Begin with a reduced chair and one bookcase. Retain shared meshes, bake small details into texture atlases and keep collisions independent. Check shadow cost, memory and pacing against the 2B.2 baseline before expanding the set.',y)
highlight('The playable scene remains at winter-cafe/hearth-2b2-v1. The earlier Intel Arc tests at D measured p99 intervals of 25.2 to 37.4 ms against a 20 ms investigation target.',y+14)
c.save()

doc=pdf.PdfDocument(str(dest))
assert len(doc)==10
check={'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'letter':True,'pages':[]}
for i,p in enumerate(doc):
    assert p.get_size()==(612,792)
    tp=p.get_textpage()
    assert tp.count_chars()>250
    for j in range(tp.count_chars()):
        l,b,r,t=tp.get_charbox(j)
        assert 0<=l<=r<=612 and 0<=b<=t<=792,(i,j,l,b,r,t)
    check['pages'].append(dict(number=i+1,characters=tp.count_chars(),withinBounds=True))
    proof=p.render(scale=1.12).to_pil()
    proof.save(T/f'p{i+1:02d}.jpg',quality=94)
    if i%2==0:
        pair=Image.new('RGB',(2*proof.width+6,proof.height),'#ddd')
    pair.paste(proof,((proof.width+6)*(i%2),0))
    if i%2:pair.save(T/f'proof{i//2+1}.jpg',quality=93)
(E/'audit-check.json').write_text(json.dumps(check,indent=2)+'\n',encoding='utf8')
print('Proof',dest,len(doc))
