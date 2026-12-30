"""Render every final audit page and check text bounds with installed PDF tools."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tmp/pdfs/python'))
import pdfplumber
import pypdfium2 as pdfium
from PIL import Image
path=ROOT/'Winter-Cafe-Technical-Audit-Phase-2B.2.pdf'
out=ROOT/'tmp/pdfs/review';out.mkdir(parents=True,exist_ok=True)
violations=[];pages=[]
with pdfplumber.open(path) as pdf:
    assert len(pdf.pages)==8
    for i,page in enumerate(pdf.pages):
        for char in page.chars:
            if char['x0']<40 or char['x1']>573 or char['top']<20 or char['bottom']>776:
                violations.append({'page':i+1,'text':char['text'],'bounds':[char['x0'],char['top'],char['x1'],char['bottom']]})
        pages.append({'page':i+1,'characters':len(page.chars),'size':[page.width,page.height]})
doc=pdfium.PdfDocument(str(path));thumbs=[]
for i in range(len(doc)):
    image=doc[i].render(scale=1.8).to_pil().convert('RGB');image.save(out/f'page-{i+1}.png')
    image.thumbnail((306,396));thumbs.append(image)
sheet=Image.new('RGB',(1224,792),'#dfe5e1')
for i,image in enumerate(thumbs):sheet.paste(image,((i%4)*306,(i//4)*396))
sheet.save(out/'contact-sheet.png')
result={'pages':pages,'textBoundViolations':violations,'renderer':'PDFium, already installed with PDF tooling',
        'manualReview':'Render all pages and inspect the resulting PNGs before delivery.'}
(ROOT/'artifacts/phase2b2/audit-layout.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'pages':len(pages),'violations':len(violations),'firstViolations':violations[:10]}))
assert not violations
