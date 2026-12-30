from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
R=Path(__file__).resolve().parents[2]
target=R/'blender/authored/phase2b3a/Winter-Cafe-2B3A-handoff.zip'
paths=[R/'Winter-Cafe-Technical-Audit-Phase-2B.3A.pdf',R/'artifacts/phase2b2/original-cameras.json',R/'artifacts/phase2b2/external-sources.json']
paths.extend(R/f'artifacts/phase2b2/cycles-{k}-1440x900.png' for k in 'AD')
paths.extend(target.parent.glob('*.blend'))
for d in ('artifacts/phase2b3a','blender/source-assets/phase2b3a','blender/phase2b3a'):
    paths.extend(p for p in (R/d).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=3) as f:
    for p in paths:f.write(p,p.relative_to(R))
with ZipFile(target) as f:
    assert f.testzip() is None
    print(len(f.namelist()),target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
