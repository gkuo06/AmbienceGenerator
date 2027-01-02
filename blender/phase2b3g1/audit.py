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
E=Path(sys.argv[1]).resolve()
T=Path(sys.argv[2]).resolve()
T.mkdir(exist_ok=False,parents=True)
dest=T/'Winter-Cafe-Technical-Audit-Phase-2B.3G.1.pdf'
summary=json.loads((Path(sys.argv[3]) if len(sys.argv)>3 else R/dest.with_suffix('.json').name).read_bytes())
g=summary['groups']
def m(k,view='D'):return g[k+'-'+view]
def f(v,d=2):return f'{v:,.{d}f}'
def signed(v):return f'{v:+.2f}'.replace('-','−')
def delta(view,k='gpu'):return m('W',view)[k]-m('B',view)[k]
def mib(x):return f(x/1048576,3)
renders={k+v:dict(filename=path+v+'.png') for v in 'A F D Wide Approach Pastry Glass Counter Contact Joinery'.split()
         for k,path in zip('BWY123',['before/B-','release/W-','cycles/','study1/W-','study2/W-','study3/W-'])}
art=summary['geometry']
boot=summary['startup']
cost=summary['diagnostics']
extra=summary['resources']
def opt(k):return cost[k+'-Pastry']['gpu']
def state(k):return 'Pass' if summary['checks'][k]['pass'] else 'Fail'
fonts=Path(os.environ.get('WINDIR',''))/'Fonts'
sans,bold,serif='Helvetica','Helvetica-Bold','Times-Roman'
if all((fonts/f).is_file() for f in ('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
    sans,bold,serif='Segoe','SegoeBold','Georgia'
    for label,fontfile in zip((sans,bold,serif),('segoeui.ttf','segoeuib.ttf','georgia.ttf')):
        pdfmetrics.registerFont(TTFont(label,str(fonts/fontfile)))
pine='#173f37';body='#203832';grey='#47605b';ochre='#93532b'
X=41;W=530;H=792
c=Canvas(str(dest),pagesize=(612,H),pageCompression=1,invariant=1)
c.setTitle('Winter Café / Phase 2B.3G.1 / The west counter and pastry display')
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
    face('PHASE 2B.3G.1 AUDIT     /     01 JAN 2027',35,8.9,x=571,right=True)
    rule(48)
    face(f'{i:02d}    /    '+rubric.upper(),73,9,bold,ochre)
    face(title,108,28.5,serif)
    rule(752)
    face('AMBIENCE GENERATOR    /    TECHNICAL REVIEW',770,8.7)
    face(f'{i:02d}    /    20',770,8.7,x=571,right=True)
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
        formatted.append([Paragraph(escape(str(entry)),style(bold if i*j==0 or entry=='Fail' else sans,10.2,13.3,'#ffffff' if i==0 else ochre if entry=='Fail' else body)) for j,entry in enumerate(row)])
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

y=page(1,'Executive summary','The west counter',
    'A small pâtisserie now faces the aisle. Four kinds of pastry share a two-tier case above walnut doors, brass pulls and a dark stone ledge.')
y=figure('release1080/J-Counter.png',y,'Interactive browser    /    Customer side, High at 1920 × 1080. The room remains open for walking and sitting.')
y=table([['Balanced · 1440 × 900','Progressive','West','Change'],
    *[[name,f(m('B',k)['gpu'])+' ms',f(m('W',k)['gpu'])+' ms',signed(delta(k))+' ms']
      for name,k in [('Fireside GPU','D'),('At the glass','Pastry'),('Diagonal view','F')]],
    ['Texture estimate',f(m('B')['residency']/1048576)+' MiB',f(m('W')['residency']/1048576)+' MiB','+1.67 MiB']],
    [166,124,117,123],y)
highlight(summary['decision']+'    /    Keep the counter opt-in. The extra surfaces fit the memory and transfer budgets. Frame pacing at the glass and an independent hardware run remain open.',y)

y=page(2,'Artistic direction','An evening service',
    'The approved 3C scene sets the scale. Look first at the dark ledge against the porcelain, then at the space around the food.')
y=figure('YCounter',y,'Blender Cycles    /    Original 3C, customer view. This is the protected scene with its full equipment, cabinetry and lighting.')
y=heading('What carries over',y)
y=para('The stone overhang, brass lines and two heights of service guide the eye along the counter. The small cards keep the names of the pastries close to the food. Cold window light gives the brass a cooler edge.',y)
y=heading('What changes in this edition',y+13)
para('The guest side moves from charcoal to oiled walnut. A wider gap between the pastries leaves room for the shadows on the liners. The original 3C file remains intact. The r2 copy records the finish and the linked croissant study.',y)

y=page(3,'Previous browser environment','From the central aisle',
    'The earlier Progressive bar established the right height and footprint. A broad top and simple cabinet faces carried most of the silhouette.')
y=figure('BCounter',y,'Previous browser    /    The pre-edit Progressive build, captured at 1440 × 900 before the first material changes.')
y=pair('BApproach','WApproach','Progressive    /    Walking toward the west wall.','West    /    Pastries become visible along the approach.',y,133)
para('The four stools, back shelving, espresso equipment and service area stay in place. The same approach remains clear.',y,mode='small')

y=page(4,'Customer-facing composition','A place to choose',
    'The case sits to one side of the customer run. Its low outline leaves a view of the room beyond and a clear stretch of counter for service.')
y=figure('WCounter',y,'West browser    /    Complete counter at the same customer position as page 3. The observer stands in the aisle, in front of the stools.')
y=heading('Reading the front',y)
y=para('A thin line of brass leads from the slab to the display. Below it, the light falls away across the apron and door frames. The repeated verticals of the joinery give the long front a scale that reads from several metres away.',y)
highlight('The browser replaces exactly 20 placeholder instances after assembly succeeds. A failed essential load leaves the earlier counter in view.',y+15)

y=page(5,'Walnut cabinetry','Following the grain',
    'Each of the fourteen fronts has its own field, rails, stiles, edge bead and two mounting points for the handle.')
y=figure('WJoinery',y,'West browser    /    Low inspection. The stool is the existing café model. Fine highlights follow the recessed fronts and foot rail.')
y=table([['Part','Construction','How it reads in motion'],
         ['Door','310 mm on 320 mm centres','A narrow seam separates adjacent frames.'],
         ['Rails and stiles','58 and 46 mm widths','The wood turns with the longer axis.'],
         ['Field','190 × 701 mm panel','A shallow setback catches the edge light.'],
         ['Pull','160 mm brass bar','Two bosses enter the backing slightly.'],
         ['Foot rail','46 mm diameter','Five struts carry it in front of the plinth.']],
        [93,163,274],y)
para('Small changes in the sampled wood region break up repeated grain. The recess and the bevels remain geometry at all distances.',y,mode='small')

y=page(6,'Stone countertop','A polished edge',
    'The polished stone catches a narrow amber reflection near the display. A softer blue band picks up the direction of the windows.')
y=cap('West browser    /    Crop from the original customer view. The mineral pattern continues behind the case and along the empty service ledge.',
      picture('WCounter',y,crop=(0,320,1120,670)))
y=pair('BJoinery','WJoinery','Progressive    /    Earlier counter profile.','West    /    The top projects beyond a shaded apron.',y,144)
y=heading('Keeping the slab distinct',y)
y=para('The top measures 4.78 × 0.99 m. A 5 mm bevel along the 43 mm slab separates the lit face from the dark edge. Fine changes in surface slope break up the reflected strip. Its falloff depends on the eye direction and the distance from the case.',y)
para('The 1.145 m working height matches the existing service layout. The stone has no separate reflection target.',y+12,mode='small')

y=page(7,'Pastry development','Two trays, six plates',
    'Five croissants and five pains au chocolat sit on paper below. Three fruit tarts and three slices of opéra occupy the smaller plates above.')
y=figure('WPastry',y,'West browser    /    At the glass. The four original 3C cards identify the two pairs of selections.')
y=heading('Spending triangles where they change the outline',y)
y=para('The curved tips and folds of the croissants come from a 994-triangle derivative of the 3C scan. Each piece varies in width, orientation and browning. The roll ends carry a spiral of dough and two chocolate centres in the colour map.',y)
y=heading('Finishing the upper shelf',y+12)
para('The turned rims catch the light beneath the fruit. Layered edges, dark glaze and a curved garnish distinguish the opéra. Small crumbs and paper fibres stay in the texture.',y)

y=page(8,'Glass and reflections','Looking along the case',
    'Glazing should first read at the corners. Too much reflection across the middle obscures the labels and turns the case into a mirror.')
y=figure('WGlass',y,'West browser    /    Oblique inspection. The two illuminated rails and the rim of the shelf identify the depth of the case.')
y=heading('One transparent batch',y)
y=para('Five thin solids use 60 triangles. The front and ends are 6 mm thick. The 7 mm shelf has a slightly stronger edge. Transparent surfaces test depth after contact shading and leave the depth buffer unchanged.',y)
y=para('A simplified window grid and warm streak move with the observer. The inspected angles keep the food visible. The panes share one draw, so overlapping faces can still blend in the wrong order at other angles.',y+11)
highlight('Short close-view diagnostic    /    Full '+f(opt('W'),3)+' ms, glass omitted '+f(opt('G'),3)+' ms. Observed difference '+signed(opt('W')-opt('G'))+' ms GPU. One 12 s pair cannot separate every source of timing noise.',y+12)

y=page(9,'Local lighting','Light beneath the shelf',
    'A warm line beneath each front rail makes the display legible. The guest side keeps a darker band beneath the projecting stone.')
y=figure('WContact',y,'West browser    /    Detail inspection through the glass. A small contact shadow sits beneath the fruit tart and another below the plate.')
y=heading('Shading without a new light pass',y)
y=para('Baked vertex colours model the direction of the light and the darker cabinet recesses. A second surface map supplies slopes and roughness. A brass highlight moves across the pulls while the interior lighting stays fixed.',y)
y=para('Soft meshes under the plinth, case and food fade to transparent. They approximate the contact region and never enter the collision model. The room exposure, fireplace animation and moving firelight remain unchanged.',y+11)
para('No new real-time light, transmission buffer, shadow pass or reflection probe.',y+13,mode='small')

y=page(10,'Browser and Blender','Across the room',
    'The angle from Camera F shows the relative weight of the counter, the equipment and the shelves in the wider composition.')
y=figure('release1080/J-F.png',y,'West browser    /    Camera F, High at 1920 × 1080. The earlier machine and shelves remain visible.',430)
y=figure('cycles1080/F.png',y,'Blender Cycles    /    Approved 3C, same camera and projection. Indirect light and the fully dressed back bar remain most distinct.',430)

y=page(11,'Iterative visual review','What changed at the glass',
    'Three studies separated construction, finish and lighting. The final pass also corrected a support gap too small to trust to the eye.')
y=pair('1Pastry','2Pastry','01    /    Reversed cards and a faint shelf made the initial arrangement difficult to read.','02    /    Correct card orientation, clearer rim and better separation between the pastries.',y,145)
y=pair('3Counter','WCounter','03    /    Local shading replaced expensive work on every lit fragment.','Release    /    Lighter folds, adjusted brass and a wider bearing surface under the end panes.',y,145)
y=heading('Why the second study stopped here',y)
y=para('The short pilot at the glass rose from about 5.7 to 10.3 ms GPU. The next study shaded the opaque foreground earlier and used a local surface response. The qualification runs on page 16 use only the corrected release.',y)
para('All four panels above are actual browser captures. The local comparison viewer preserves ten matched viewpoints for every study.',y+10,mode='small')

y=page(12,'Geometry conversion','A smaller working set',
    'The complete 3C bar contains about 1.8 million placed triangles. The comparison below counts only the guest counter, case and pastry selection.')
y=table([['Section','Triangles','Representation'],
  ['Walnut and stone','6,656','Counter body, fronts, slab, handles and foot rail'],
  ['Display structure','1,028','Base, rails, uprights, brass fittings and strips'],
  ['Service','11,714','Food, plates, liners, trays and printed cards'],
  ['Glazing','60','Five thin panels in one indexed draw'],
  ['Contact shading','1,600','Depth-tested falloff beneath supported items'],
  ['Complete addition','21,058','Five batches, three materials']],
  [145,91,294],y)
y=heading('Placed triangles in the selected area',y)
y=bars([('Original 3C',374786,'374,786',True),('West browser',21058,'21,058',False)],y)
y=para('The browser uses 94.38% fewer triangles for this selection. It also serves fewer pastries. This ratio includes selective reconstruction and changes to the arrangement. It does not measure decimation quality for a fixed set of meshes.',y)
y=heading('Net cost in the camera',y+14)
y=para('The five batches replace earlier instances. At the glass the net increase is 20,750 triangles and four calls. Camera F gains 20,798 and five calls. The first-person route passes in and out of the view frusta, so its row uses the mean per sampled frame.',y)
highlight('The close and wide views matter. At Camera D the replacement is culled and the old instance batches submit slightly less geometry.',y+13)
y=page(13,'Materials and textures','Two shared maps',
    'One opaque material serves the joinery, display frame and service batch. The separate glass and contact materials need no textures.')
y=table([['Map','Entry WebP','Final BC7','Colour space','GPU estimate'],
         ['Fond','384²','1,024²','sRGB','1,398,128 B'],
         ['Grain','192²','512²','Linear','349,552 B']],
        [80,94,96,104,156],y)
y=para('Fond carries wood, stone, pastry, paper, laminated ends and four label designs. Grain carries two slope components and roughness. The secondary sampler supplies linear data. It never controls the opacity of the solid surfaces.',y)
y=heading('Sampling the surface',y+14)
y=para('UASTC blocks transcode through the existing Basis worker. The full maps have 11 and 10 mip levels. Their 1.67 MiB estimate includes the smallest BC7 blocks. Wood and croissant detail reuse the project’s two CC0 sources from Poly Haven.',y)
y=heading('Close-view controls',y+14)
y=table([['Single 12 s run','GPU median','Draws','Triangles','Scene maps']]+[
   [label,f(opt(k))+' ms',f(cost[k+'-Pastry']['calls'],0),f(cost[k+'-Pastry']['triangles'],0),f(cost[k+'-Pastry']['residency']/1048576)+' MiB']
   for k,label in zip('WKPGSTV',['Complete','Joinery only','No food or trays','No glazing','No local accents','Compact west','WebP west'])],
   [143,110,68,97,112],y)
para('The rows change visible coverage and depth rejection. They overlap in cost. WebP here replaces only the two west finishes. Its smaller download expands to uncompressed GPU storage.',y,mode='small')

y=page(14,'Progressive resource delivery','First draw to full detail',
    'Entry uses the final shape, two light WebP maps and a 24,016-byte scan. The existing espresso queue promotes the surfaces one at a time.')
y=table([['HTTP body','Progressive','West','Addition']]+[
    [label,*[mib(extra[k][field])+' MiB' for k in ['B','W','added']]]
    for field,label in [('essential','At entry'),('deferred','After entry'),('encodedBody','Complete')]],
    [149,130,126,125],y)
y=para('The additional six requests include the lazy module. There is one copy of the Basis decoder for the room. The pre-edit page transferred 693 fewer encoded bytes than Progressive in the comparison build.',y)
y=heading('Local readiness, three trials per cell',y+12)
y=table([['Browser state','Progressive entry','West entry','Full B','Full W']]+[
 [name,*[f(boot[k+'-'+v][key],0)+' ms' for key in ['interactive','readyDraw'] for k in 'BW']]
 for name,v in [('Fresh process','fresh'),('New context','context'),('Warm cache','warm')]],
 [133,122,99,88,88],y)
y=para('Entry marks the first interactive state. Full records the next draw after the assets settle. These medians start at navigation on localhost and exclude process launch. They do not predict a cold internet connection.',y)
peak=max(x for v in boot.values() for x in v.get('peaks',[]))
y=heading('Brief overlap during promotion',y+12)
y=para('WebGL allocation and deletion records put the highest additional texture estimate at '+f(peak/1048576)+' MiB during promotion and 1.67 MiB afterward. The estimate counts simultaneous mip storage for the west group. Decoder memory, driver overhead and the rest of the room are excluded.',y)
highlight('If a compressed map fails, the browser retries that map as WebP. If both fail, its compact version stays on screen. The geometry never swaps during promotion.',y+12)

y=page(15,'Physical placement','A gap at the end pane',
    'A support check found 1.5 mm of daylight where the glass crossed the bevel. The stone bed now reaches beneath both end panels.')
y=cap('West browser    /    Glazing, corner fixings, liner and tray. The 1.228 m bed has a 1.5 mm edge chamfer inside the existing footprint.',picture('WPastry',y,crop=(630,360,1440,760)))
y=table([['Injected fault','Displacement','Detection'],
 ['Croissant above paper','+10 mm','Floating'],
 ['Roll below liner','−5 mm','Penetration'],
 ['Plate above shelf','+8 mm','Floating'],
 ['Front outside its channel','+8 mm','Misaligned'],
 ['Body off plinth','+14 mm','Floating'],
 ['Handle boss too deep','−6 mm','Penetration beyond socket']],
 [205,121,204],y)
y=para('The release passed 345 checks across 334 named spans. Projected triangle contacts use a 0.45 mm tolerance for most joints. Separate checks cover the floor, channel alignment, allowed fastener depths and nearby stool clearances.',y)
para('The 79 colliders match the earlier build. Stool seats clear the slab by 235 mm and the foot rail by 137 mm in plan.',y+10,mode='small')

y=page(16,'Hardware performance','Five matched views',
    'Intel Arc integrated graphics, Core Ultra 9 185H and ANGLE D3D11. Both versions ran at 1440 × 900, Balanced, DPR 1 and the 60 FPS limit.')
poses=[('D','D · fire'),('Walk','Walking'),('Pastry','At glass'),('Wide','Wide'),('F','F · room')]
y=table([['View','FPS','CPU','GPU','GPU p95','p99','Calls','Visible']]+[
  [name+' '+k,*[f(r[field],n) for field,n in [('fps',2),('cpu',2),('gpu',2),('gpu95',2),('p99',1),('calls',1 if v=='Walk' else 0),('triangles',0)]]]
  for v,name in poses for k in 'BW' for r in [m(k,v)]],[94,55,54,54,69,48,64,92],y)
y=para('B    /    3F Progressive. W    /    Complete west counter. CPU submission, GPU duration and frame intervals in ms. Visible counts are submitted triangles. Walking uses samples every 15 draws.',y,mode='small')
y=para('Three alternating one-minute windows per build and view, on AC power. Results use the median of the three trial statistics. The route uses keyboard input. The three static inspection views reuse the seated scheduler with verified camera matrices.',y+10)
y=heading('The slowest intervals',y+12)
y=para(summary['pacingNote'],y)
para('The raw trials ran in headed Chromium '+summary['browser']+' on a private Windows desktop. Headless regression tests are excluded. All three traced repeats are separate from this table.',y+10,mode='small')

y=page(17,'Incremental budget','Testing the limits',
    'Matched views protect against a misleadingly cheap result at the fire. The table also flags single runs that the group median can hide.')
checks=summary['checks']
rows=[
 ('cameraDelta','Extra GPU at D','≤ 0.75 ms','ms'),
 ('delta','Extra GPU, worst view','≤ 0.75 ms','ms'),
 ('gpu','Seated GPU median','≤ 14.00 ms','ms'),
 ('gpu95','Seated GPU p95','< 15.50 ms','ms'),
 ('p99','Worst group p99','≤ 18 ms','ms'),
 ('everyP99','Worst single-run p99','≤ 18 ms','ms'),
 ('calls','Additional calls','≤ 8',''),
 ('triangles','Additional triangles','≤ 25,000',''),
 ('texture','BC7 residency increase','≤ 6 MiB','MiB'),
 ('essential','Essential increase','≤ 0.20 MiB','MiB'),
 ('deferred','Deferred increase','≤ 1.25 MiB','MiB'),
 ('extraPasses','Shadow or probe passes','0 extra','')]
def value(key,u):
    x=checks[key]['measured']
    if u=='MiB':return mib(x)+' MiB'
    if u=='ms':return (signed(x) if key in ['cameraDelta','delta'] else f(x))+' ms'
    return f(x,0)
y=table([['Criterion','Target','Measured','Result']]+[[name,limit,value(k,u),state(k)] for k,name,limit,u in rows],
        [193,124,132,81],y)
y=heading('Median GPU change by view',y)
y=para('    ·    '.join(name+' '+signed(delta(k))+' ms' for k,name in poses),y)
y=para('Small negative differences include timing variation and changes in how much of the room is hidden by opaque surfaces. The measurements do not establish a general speed improvement.',y+9)
highlight('The close view failed in two of three minutes. The case also ran below 5 ms median GPU time. Keep the 18 ms pacing limit and investigate before extending the bar.',y+11)

y=page(18,'Regression and preservation','What stays intact',
    'The working copy is separate from 3C. The release uses local browser derivatives, so the live scene never opens a Blender master.')
y=pair('WJoinery','WD','West    /    Geometry and contact review.','West    /    Camera D matches the original PNG byte for byte.',y,141)
y=table([['Check','Outcome']]+summary['verification'],[179,351],y)
y=para('The source starts at ae7b4bfa0fca. The reviewed build includes local changes. All 57 production files have SHA-256 entries in the companion JSON. Git carries the code. OneDrive carries the protected artwork.',y)
y=para('The accepted parent predates four new pins. Shared verification flags that difference. The separate local check passes. R2 preserves the unused image omitted on the first save. Both studies remain in place.',y+10)
para('The local folder holds the viewer, captures, timings and SHA-256 list. No publication or new baseline.',y+10,mode='small')

y=page(19,'Remaining limitations','What the glass cannot show',
    'The strongest match is the outline of the case against the ledge. The difference in bounced light is clearest around the plates and under the pastries.')
y=pair('WPastry','YPastry','West browser    /    Compact geometry and local shading.','3C Cycles    /    Denser display and real light transport.',y,157)
y=para('At close range the tarts are more regular and the crumb less detailed. The cards need the full finish for their finest lettering. The room reflected in the glass is an approximation. The machinery and shelving behind it remain the earlier browser models.',y)
y=heading('Secondary settings on the primary computer',y+12)
y=table([['Diagnostic','D GPU','D FPS','Glass GPU','Glass FPS']]+[
 [title,*[f(cost[k+'-'+v][stat])+(' ms' if stat=='gpu' else '') for v in ['D','Pastry'] for stat in ['gpu','fps']]]
 for title,k in [('High','J'),('Automatic','Y'),('West WebP','V')]], [137,98,91,108,96],y)
wide=summary['widescreen']
y=para('Single 15 s seated and 12 s counter runs above, 1440 × 900. Qualification on the second physical computer is pending.',y,mode='small')
para('At a 1920 × 1080 viewport the fire ran at '+f(wide['H-D']['fps'],1)+' FPS in Progressive High and '+f(wide['J-D']['fps'],1)+' FPS in West High. West Automatic held '+f(wide['Y-D']['fps'],1)+' FPS at 1517 × 853. This separate check lasted 12 seconds per case.',y+8)

y=page(20,'Recommendation','Before adding another bay',
    'Keep the current default. Recheck the counter under the same conditions on the second machine before extending the service area.')
y=figure('WWide',y,'West browser    /    The fireplace and pastry case in the same composition. The centre aisle and existing approaches remain open.',455)
y=heading('Independent qualification',y)
y=para('Use the reviewed source and verify the 57 build hashes. Run west:qualify with the full suite on AC power. Compare the close-up, the moving route and the fire separately. Preserve each trial and inspect traced gaps before interpreting the medians.',y)
y=para('Check the oblique panes and compact labels on the second GPU. Keep service equipment, the gallery and exterior outside this increment.',y+10)
highlight(summary['decision']+'    /    '+summary['next'],y+12)

c.save()
proof=pdf.PdfDocument(dest)
assert len(proof)==20
pages=[]
for i,p in enumerate(proof):
    assert tuple(p.get_size())== (612,792)
    text=p.get_textpage().get_text_bounded()
    assert 'PHASE 2B.3G.1 AUDIT' in text and 'TECHNICAL REVIEW' in text
    pages.append(len(text))
    p.render(scale=1.3).to_pil().save(T/f'page-{i+1:02d}.png')
(T/'audit-check.json').write_text(json.dumps(dict(file=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
    pages=len(pages),textLengths=pages,dimensions='US Letter, portrait',rasterized=len(pages)),indent=2)+'\n','utf8')
print(dest,pages)
