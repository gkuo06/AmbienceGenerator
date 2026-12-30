"""Generate original letterpress plates. No system fonts or external text required."""
from io import BytesIO
from pathlib import Path
from math import sin,cos,pi
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
import pypdfium2 as pdf
DEST=Path(__file__).resolve().parents[1]/'source-assets/phase2b3b'
DEST.mkdir(exist_ok=True,parents=True)
def sheet(w,h):
    global stream,c
    stream=BytesIO()
    c=canvas.Canvas(stream,pagesize=(w,h),invariant=1)
def finish(name):
    c.showPage()
    c.save()
    doc=pdf.PdfDocument(stream.getvalue())
    doc[0].render(scale=2).to_pil().convert('L').save(DEST/(name+'.png'))
def title(t,x,y,size,font='Times-Roman'):
    c.setFont(font,size)
    c.drawCentredString(x,y,t)
def sprig(x,y,r):
    c.saveState()
    c.translate(x,y)
    c.scale(r,r)
    c.setLineWidth(.017)
    c.bezier(-.15,-.9,.07,-.3,-.04,.25,.15,.92)
    for sign in [-1,1]:
        for i in range(5):
            h=-.68+.27*i+sign*.07
            c.saveState()
            c.translate(h*.15,h)
            c.rotate(sign*(52-i*4))
            p=c.beginPath()
            p.moveTo(0,0)
            p.curveTo(.16,.19,.045,.28,0,.43)
            p.curveTo(-.13,.25,-.08,.18,0,0)
            c.drawPath(p,fill=1)
            c.restoreState()
    c.restoreState()

names=['LES QUAIS','BRUME','LA LISIÈRE','SOUS LA NEIGE','HIVER BLEU','LE PASSANT','LAMPES','LUCIOLES','HAUTE MER','LES HEURES','NUIT DE LIN','FABLES','LES CÈDRES','SUR LE PONT','ÉCLATS','LUEURS','LES PINS','FLORE','LAVIS','LÉGENDES','LUNE ROUSSE','RIVAGES','LE REFUGE','AU JARDIN']
sheet(640,768)
for i,name in enumerate(names):
    c.saveState()
    c.translate(i%4*160,i//4*128+64)
    title(name,80,8,15 if len(name)<10 else 13,'Times-Bold')
    c.setLineWidth(.9)
    c.line(54,0,106,0)
    title(['E. Morel','H. Artois','C. Derval','L. Varenne','R. Verneuil'][i%5],80,-17,13,'Times-Italic')
    sprig(80,-39,11)
    c.restoreState()
finish('spines')
sheet(420,600)
for inset in (16,20,33):
    c.setLineWidth(2 if inset==20 else .9)
    c.rect(inset,inset,420-2*inset,600-2*inset)
for x in (33,387):
    for y in (33,567):
        c.circle(x,y,6,fill=1)
title('C A R N E T S   D U   N O R D',210,515,13)
title('Les heures',210,421,45,'Times-Italic')
title('de givre',210,380,43,'Times-Italic')
c.ellipse(145,139,275,328)
c.ellipse(149,143,271,324)
sprig(210,236,80)
title('É L I S E   V A R E N N E',210,92,17)
title('ÉDITIONS DES ORMES   /   PARIS',210,52,9)
finish('gilt')
sheet(1200,840)
paragraphs=[
"Le premier tramway venait de quitter la place. À travers le verre, les façades avaient pris la couleur des violettes sèches. Elle retrouva sa table dans la petite librairie, tout au fond de la salle, près du feu.",
"À cette heure le quartier tenait dans la buée de la vitre. Un garçon traversa la rue en portant sous le bras un grand morceau de ciel dans un cadre doré.",
"Sur la page blanche elle dessina le virage du fleuve et les trois arches du pont. Au bout de chaque ligne elle réservait un peu de place pour la neige.",
"La pendule du comptoir avait plusieurs minutes de retard. On disait que le libraire la réglait ainsi tous les ans au retour du froid.",
"Elle ouvrit le carnet à la date du dernier voyage. Entre les pages reposait encore la petite feuille de saule qu'il lui avait donnée à la gare.",
"Dehors, on allumait déjà les réverbères. Leurs lueurs glissaient sur les pavés et venaient se mêler aux reflets des lampes dans les cuivres de la galerie.",
"Dans l'allée étroite un chat se glissa entre deux piles de livres. Elle suivit des yeux le mouvement lent de sa queue, qui disparut au détour d'un dictionnaire.",
"Elle reprit sa plume. La ville pouvait attendre encore un instant."
]
for b in range(2):
    c.saveState()
    c.translate(b*600,0)
    title(['É L I S E   V A R E N N E','L E S   H E U R E S   D E   G I V R E'][b],300,776,13)
    title(str(74+b),300,42,16)
    top=722
    if not b:
        sprig(300,646,56)
        title('VIII',300,546,23)
        title('La place des Ormes',300,498,32,'Times-Italic')
        top=444
    c.setFont('Times-Roman',18)
    for p in (paragraphs[:3] if not b else paragraphs[3:]):
        for line in simpleSplit('     '+p,'Times-Roman',18,431):
            c.drawString(83,top,line)
            top-=24
        top-=9
    assert top>34,top
    c.restoreState()
finish('winter')
