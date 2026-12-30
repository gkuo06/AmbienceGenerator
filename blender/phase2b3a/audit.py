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

E=ROOT/'artifacts/phase2b3a'
def read(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))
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
destination=ROOT/'Winter-Cafe-Technical-Audit-Phase-2B.3A.pdf'
c=canvas.Canvas(str(destination),pagesize=(612,792),pageCompression=1)
c.setTitle('Winter Café - Phase 2B.3A Technical Audit')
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
    tracked('PHASE 2B.3A AUDIT   ·   29 DEC 2026',X+W,35.5,True)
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

# Report content
stats=read('final.json')
qa=read('master-check.json')
comp=read('comparison.json')
geometry=read('recovery/geometry.json')
hearth=read('recovery/authored-geometry.json')
A='cycles-A-1920x1080.png'
D='cycles-D-1440x900.png'

def pair(left,right,y,h):
    w=(W-9)/2
    picture(left,y,h,width=w)
    return picture(right,y,h,width=w,x=X+w+9)

y=page(1,'Executive summary','Phase 2B.3A technical audit',
 'The new Cycles master brings warm light to the tables and bookshelves while preserving the approved architecture and camera poses.')
y=picture(A,y,239)
y=para('Cycles / Camera A / Winter evening, cropped from the 1920 × 1080 entrance render.',y,'small',12)
y=para('What the lighting study established',y,'h2')
y=para(f'The separate Blender scene contains <b>{stats["objects"]:,} objects</b> including hidden sources and <b>{stats["lights"]} active lights</b>. Six pairs of studies guided the placement of amber pendants, shelf lighting, candlelight and cool window light.',y)
y=para('The final entrance and hearth renders preserve the original sightlines. All six camera poses passed the in-scene check. The packed master reopened with Camera A active and all file-backed textures present.',y)
y=callout('<b>Milestone finding /</b> The offline scene establishes the lighting direction. The playable café still uses the Phase 2B.2 fireplace and lighting.',y)
y=para('Guide 02 Entrance comparison · 03 Materials · 04 Lighting · 05 Visual studies<br/>06 Hearth comparison · 07 Rendering and alignment · 08 Verification and handoff',y,'small')

y=page(2,'Entrance comparison','Light along the central aisle',
 'The original ceiling drew attention away from the reading tables. Four suspended bulbs now lead the eye toward the fire.')
y=pair('../phase2b2/cycles-A-1440x900.png',A,y,162.65)
y=para('Camera A / Phase 2B.2 at left and Phase 2B.3A at right. Both images show the same vertical framing.',y,'small',12)
y=table(['Element','Original entrance','Revised entrance'],[
 ['Exposure','The brightest patch sits on the ceiling.','Local pools separate the tables from the darker aisle edges.'],
 ['Color','Orange light blends plaster, timber and parquet.','Neutral plaster separates amber highlights from cool winter glazing.'],
 ['Architecture','A bare stair wall and repeated shelf bays dominate the back of the room.','Framed paintings, brass fittings and shelf lights break up the long surfaces.'],
 ['Foreground','Cups and books sit under broad light.','Flowers, candles and reflections give each table a distinct silhouette.']
],[102,196,231.5],y)
y=para('Where the reference differs',y,'h2')
y=para('The supplied image shows a taller chimney breast, more street frontage and a denser arrangement of furniture. Preserving the camera and room leaves more ceiling in view and keeps the original spacing between chairs.',y)
y=para('Comparison method / The 16:9 render loses 96 pixels at each side before scaling to 1440 × 900. The delivered entrance image retains the full width.',y,'small')

y=page(3,'Architectural materials','Walnut, plaster and brass',
 'The direction of the grain, the width of the joints and the shape of the edges determine how the floor reflects the fireplace.')
y=table(['Surface','Construction in Blender'],[
 ['Herringbone','810 × 135 mm boards laid at right angles with 1.1 mm joints and 0.65 mm bevels. Five tints and offset UVs vary the grain.'],
 ['Millwork','Walnut finishes use 1.4 m and 1.7 m repeats. Shelf lips, inset trim and layered cornices catch narrow highlights.'],
 ['Plaster','A 3 m texture repeat gives the walls a fine mineral surface. Color, roughness and normal maps control the finish.'],
 ['Metalwork','Directional roughness softens reflections on brass collars, balusters, rail edges and stair nosings.'],
 ['Glazing','A transparent shader and Fresnel reflections approximate thin glass. The back faces transmit light without a second bright rim.']
],[120,409.5],y)
y=picture(A,y,126,focus='bottom')
y=para('Entrance detail / Individual walnut boards follow the central aisle. The gallery uses the same pattern.',y,'small',10)
y=para('Photographic material sources',y,'h2')
y=para('Poly Haven supplied the CC0 maps. Dark Wood by Dimitrios Savva, Rico Cilliers and Dario Barresi provides the walnut appearance. Charlotte Baglioni created Plastered Wall 02. The fireplace retains Bark Brown 01 and Rough Wood by Rob Tuytel.',y)
y=para('Sources / sources.json records the 14 maps, download locations and SHA-256 values. The new 2K sets include diffuse color, roughness and OpenGL normals.',y,'small')

y=page(4,'Architectural lighting','Warm pools and winter light',
 'The windows, reading lamps and fire illuminate different parts of the room. Shadow between those sources keeps the room legible.')
y=picture(A,y,139)
y=para('Camera A / The west windows bring blue light into the room. Picture lights illuminate the stair wall.',y,'small',12)
y=table(['Light group','Treatment'],[
 ['Pendants','Four amber shells surround visible bulbs and turned brass sockets. Point lights and downward area lights illuminate the tables.'],
 ['Reading areas','Three gallery lamps and one window lamp light the books. Each main table has a fluted votive with its own warm source.'],
 ['Shelves and bar','Concealed strips, shelf lamps, cabinet lighting and a low plinth wash separate the joinery from the floor.'],
 ['Exterior','Cool west and south sources complement the sky. The west courtyard contains 3,700 stationary snow particles.'],
 ['Fireplace','Separate sources illuminate the coals, mantel and aisle. Eight emissive volumes form the stationary flames.']
],[119,410.5],y)
y=para('Indirect illumination',y,'h2')
y=para('Cycles traces up to 12 bounces, including six diffuse and six glossy. Broad sources supplement reflected light at the hearth, counter and aisle. The light levels reflect visual judgments rather than photometric measurements.',y)
y=para('Wall art / Claude Monet, Arrival of the Normandy Train, Gare Saint-Lazare (1877) and Stacks of Wheat (End of Day, Autumn) (1890–91). Art Institute of Chicago, public domain. See prints.json.',y,'small')

y=page(5,'Visual development','Six rounds of visual review',
 'Each study paired the standing entrance with the seated hearth. The close view exposed details that were hard to see from the door.')
y=pair('v1-A.png','v4-A.png',y,135)
y=para('Camera A / First lighting study at left. The fourth study restores transparency to the amber globes.',y,'small',11)
y=table(['Study','Observation and revision'],[
 ['01 / First light','The front tables were too bright. Upper boards extended past the balcony edge.'],
 ['02 / Composition','Cut the parquet flush, reduced direct light and added flowers, greenery and framed art. The aisle reflected a broad bright patch.'],
 ['03 / Reflections','Softened the aisle reflection and moved the obscured candle. The globe edges became bright rings.'],
 ['04 / Glass','Corrected the back faces of glass surfaces. Refitted the page block and added a fine rim to the coffee.'],
 ['05 / Full size','The full-resolution pair revealed overexposed flame cores, faceted cups and a picture frame too close to the handrail.'],
 ['06 / Finish','Raised the paintings, reshaped the porcelain, adjusted the flame volumes and added warmer embers.']
],[129,400.5],y)
y=callout('<b>Review method /</b> Studies 1–4 and 6 used 12 samples at half resolution. Study 5 and the final pair used the full output sizes with up to 256 samples.',y)

y=page(6,'Hearth comparison','Firelight at the armchair',
 'Camera D retains the original sign, brass finials and coffee landmark. The new lighting reveals more of the room beyond the chair.')
y=pair('../phase2b2/cycles-D-1440x900.png',D,y,162.65)
y=para('Camera D / Original at left and revised at right. Both source images measure 1440 × 900.',y,'small',12)
y=para('Reading the foreground',y,'h2')
y=para('Oblique light reveals the walnut grain, gilt cup rim and cloth binding. The shelf lamp gives the room a second point of interest beyond the fire. The pale stone surround keeps its color as the bricks warm toward the fuel bed.',y)
y=table(['View','Phase','5th percentile','Median','95th percentile'],[
 [label,phase,*comp[k][variant]['p05_p50_p95']]
 for k,label in [('A','Entrance'),('D','Hearth')] for phase,variant in [('2B.2','original'),('2B.3A','revised')]
],[104,77,118,103,127.5],y)
y=para('Display luma / Percentiles use an 8-bit scale after matching the frame boundaries. These values describe image contrast. They do not measure room illuminance.',y,'small',11)
y=callout('<b>Visual limits /</b> The seated view still reveals simplified cushions and regular rows of books. The flames are stationary and retain a stylized taper.',y)

y=page(7,'Rendering and alignment','Cycles output and camera checks',
 'The wider entrance frame uses the original vertical field of view. Reopening the saved scene confirms the camera transforms.')
y=picture(D,y,148)
y=para('Cycles / Camera D / Detail from the final seated render. The original vertical sensor fit remains in place.',y,'small',12)
y=table(['Camera','Output','Render time','Matrix error'],[
 [k,size,f'{stats["views"][k]["seconds"]:.1f} s',f'{qa["cameraWorldMatrixMaxErrors"][k]:.3g}']
 for k,size in [('A','1920 × 1080'),('D','1440 × 900')]
],[86,140,137,166.5],y)
y=para('Matrix error / Largest absolute element difference from the archived Three.js world matrix after conversion to Blender coordinates. Render times exclude scene construction.',y,'small',12)
y=para('Device and rendering settings',y,'h2')
y=para(f'Blender {stats["blender"]} used OptiX on the {stats["devices"][0]}. The final renders used up to 256 samples, a 0.008 adaptive threshold and denoising. AgX Medium High Contrast at +0.34 EV produced 16-bit RGB PNGs without a bloom filter or an external grade.',y)
y=para('Camera verification',y,'h2')
y=para('All six camera world matrices matched their values before the art pass. Cameras A and D retained a 24 mm vertical sensor, 18.130022 mm lens, 67° vertical field of view and clipping distances of 0.055–90 m.',y)
y=para('Evidence / final.json records the render settings and timings. master-check.json records the saved file hash, active camera, image checks and matrix errors.',y,'small')

y=page(8,'Engineering handoff','Verification and remaining work',
 'The packed master opens independently of the browser. Preserve both Blender files and the source maps outside Git.')
y=table(['Check','Recorded result'],[
 ['Scene recovery',f'The isolated export passed transform and bounds checks for {geometry["meshes"]:,} meshes. Maximum bounds error was {geometry["maxBoundsErrorMetres"]:.9f} m.'],
 ['Fireplace',f'The original scripts and eight verified maps reproduced {hearth["objects"]} meshes and {hearth["triangles"]:,} triangles.'],
 ['Packed master',f'Camera A opened at 1920 × 1080. All {qa["packedImages"]} file-backed images with paths were packed.'],
 ['Browser','The existing asset, player navigation, seating and 79 colliders remain unchanged. No new browser benchmark was run.']
],[125,404.5],y)
y=callout('<b>Recovery limit /</b> The original ignored Blender files were absent from this checkout. The recovered scene cannot establish binary identity or preserve unrecorded manual edits. The archived 2B.2 images remain the comparison baseline.',y)
y=para('Reproduce and review',y,'h2')
y=para('Follow blender/phase2b3a/README.md. Keep recovered-2B2.blend separate from Winter-Cafe-2B3A.blend. Save manual edits under a new filename before rebuilding the scripted master.',y)
y=para('Transfer to Three.js',y,'h2')
y=para('Bake indirect light, shelf washes and contact shadows into UV1 lightmaps. Retain tiled materials on UV0. A normal and roughness atlas can reproduce board joints. Instance repeated fittings and keep reflections, animated flames and snow live.',y)
y=para('Phase 2B.2 recorded 25.2–37.4 ms p99 at D on Intel Arc against a 20 ms investigation target. Measure each asset group separately. Recheck all views, memory, suspension, fallback and the navigation circuit before adopting the changes.',y,'small')
c.save()

import pypdfium2 as pdf
doc=pdf.PdfDocument(str(destination))
assert len(doc)==8
sheet=Image.new('RGB',(4*306,2*396),'white')
for i,p in enumerate(doc):
    assert p.get_size()==(612,792)
    tp=p.get_textpage()
    assert len(tp.get_text_range())>300
    for j in range(tp.count_chars()):
        l,b,r,t=tp.get_charbox(j)
        assert l>=0 and r<=612 and b>=0 and t<=792,(i,j,l,b,r,t)
    sheet.paste(p.render(scale=.5).to_pil(),(i%4*306,i//4*396))
(ROOT/'.local').mkdir(exist_ok=True)
sheet.save(ROOT/'.local/audit-check.jpg',quality=95)
print(destination,len(doc))
