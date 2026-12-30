import json,subprocess,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2]
records=[]
def read(url):return subprocess.check_output(['curl.exe','-fsSL','--retry','2',url])
for j,number in enumerate((16571,14624)):
    info=json.loads(read(f'https://api.artic.edu/api/v1/artworks/{number}'))['data']
    assert info['is_public_domain']
    url=f"https://www.artic.edu/iiif/2/{info['image_id']}/full/843,/0/default.jpg"
    data=read(url)
    (root/f'blender/source-assets/phase2b3a/print{j}.jpg').write_bytes(data)
    records.append(dict(title=info['title'],artist=info['artist_title'],date=info['date_display'],source=f'https://www.artic.edu/artworks/{number}',url=url,sha256=hashlib.sha256(data).hexdigest(),license='Public domain / Art Institute of Chicago CC0'))
    (root/'artifacts/phase2b3a/prints.json').write_text(json.dumps(records,indent=2))
