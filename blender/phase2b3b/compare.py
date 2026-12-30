"""Side-by-side presentation plates from full, matched Cycles images."""
from io import BytesIO
from pathlib import Path
import hashlib,json
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
import pypdfium2 as pdf
R=Path(__file__).resolve().parents[2]
E=R/'artifacts/phase2b3b'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
after=json.loads((E/'final.json').read_text(encoding='utf8'))
before=json.loads((E/'asset-manifest.v1.json').read_text(encoding='utf8'))
results={}
for k,label in [('A','Entrance'),('D','Hearth')]:
    rec=after['views'][k]
    w,h=rec['resolution']
    src=R/'artifacts/phase2b3a'/rec['file']
    dst=E/rec['file']
    assert digest(src)==before['base'][src.relative_to(R).as_posix()]
    assert digest(dst)==rec['sha256']
    gap=20
    width=2*w+3*gap
    out=BytesIO()
    c=Canvas(out,pagesize=(width,h+146),invariant=1)
    c.setFillColor(HexColor('#122f2b'))
    c.rect(0,0,width,h+146,fill=1,stroke=0)
    for i,(p,title) in enumerate([(src,'Architectural light'),(dst,'Furniture and environment')]):
        x=gap+i*(w+gap)
        with Image.open(p) as im:
            assert im.size==(w,h)
            c.drawImage(ImageReader(im.convert('RGB')),x,gap,w,h)
        c.setFillColor(HexColor('#ebbc83'))
        c.setFont('Helvetica-Bold',20)
        c.drawString(x+13,h+107,'L’HIVER     /     CAMERA '+k+'     /     '+label.upper())
        c.setFillColor(HexColor('#fcf1df'))
        c.setFont('Times-Roman',48)
        c.drawString(x+10,h+51,'2B.3'+('B' if i else 'A')+'    '+title)
        c.setFont('Helvetica',23)
        c.drawRightString(x+w-10,h+56,f'{w} × {h}     /     CYCLES')
    c.showPage()
    c.save()
    doc=pdf.PdfDocument(out.getvalue())
    plate=E/f'comparison-{k}.png'
    doc[0].render(scale=1).to_pil().save(plate)
    results[k]=dict(before=digest(src),after=digest(dst),plate=digest(plate),resolution=[w,h],crop=False)
    print(plate.name,plate.stat().st_size)
(E/'comparison.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
