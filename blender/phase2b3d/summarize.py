"""Validate matched views, hashes and timings. Emit one record per run and one per cell."""
from pathlib import Path
import hashlib
import statistics
import json
import csv
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'artifacts/phase2b3d'
ASSETS = ROOT/'public/assets/hearth/phase2b3d/v1'


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify(paths):
    cy = read(OUT/'reference/renders.json')
    assets = read(ASSETS/'inventory.json')
    approved = read(ROOT/'scripts/handoff/approved.json')['assets']
    master = 'blender/authored/phase2b3c/Winter-Cafe-2B3C.blend'
    assert cy['masterSHA256']==assets['master']==approved[master]
    for path,h in assets['inputs'].items():
        assert digest(ROOT/path)==h==approved[path],path
    for path,m in assets['files'].items():
        assert digest(ASSETS/path)==m['sha256'],path
    original = read(paths['A']/'A-capture.json')
    flags = ['position','worldMatrix','projectionMatrix','quaternion','near','far','verticalFov','resolution','aspect']
    def check(a,b):
        for f in flags:
            assert a[f]==b[f],(a['id'],f)
    errors = {}
    for key,cam in cy['cameras'].items():
        assert digest(OUT/'reference'/f'Cycles-{key}.png')==cam['sha256']
        assert cam['error']<1e-6
    for name,d in paths.items():
        cap = read(d/f'{name}-capture.json')
        assert cap['colliders']==original['colliders']
        assert [v['id'] for v in cap['cameras']['views']]==list('BCDEF')
        for a,b in zip(cap['cameras']['views'],original['cameras']['views']):
            check(a,b)
        for key,v in cap['views'].items():
            assert digest(d/f'{name}-{key}.png')==v['sha256']
            check(v['camera'],original['views'][key]['camera'])
        marks = cap['views']['D']['probe']['landmarks']
        expected = [[573,87],[441,691],[785,583],[896,618]]
        assert len(marks)==4
        errors[name] = [sum((u-v)**2 for u,v in zip(p['pixel'],q))**.5 for p,q in zip(marks,expected)]
        assert max(errors[name])<2
    return dict(colliders=len(original['colliders']),matched=['A','B','C','D','E','F','Walk'],
                pixelErrors=errors,master=assets['master'],sharedInputs=len(assets['inputs']))


def cell(label,mode,path):
    rows = []
    for i in range(1,4):
        raw = read(path/f'{label}-{mode}-{i}.json')
        info = raw['info']
        b = raw['benchmark']
        assert raw['headless'] is False and raw['backgroundDesktop'] and info['visibility']=='visible'
        assert (b['width'],b['height'],b['quality'])==(1440,900,'balanced')
        assert b['elapsedMs']>=60000 and not b['uncapped'] and not raw['collisions']
        assert info['fireplace']=='authored'
        if mode=='Walk':
            assert raw['turns']>=10
        f = b['frameMs']
        gpu = b['gpuMs'] or {}
        rows.append(dict(configuration=label,view=mode,run=i,frames=f['samples'],fps=b['fps'],median=f['median'],
                         p95=f['p95'],p99=f['p99'],max=f['max'],over20=b['gaps']['over20ms'],
                         over33=b['gaps']['over33_3ms'],longTasks=len(raw['longTasks']),
                         gpuMedian=gpu.get('median'),gpuP95=gpu.get('p95'),gpuP99=gpu.get('p99'),
                         gpuMax=gpu.get('max'),cpuMedian=b['cpuMs']['median'],cpuP99=b['cpuMs']['p99'],
                         calls=raw['calls']['mean'],triangles=raw['triangles']['mean'],textures=b['textures'],
                         textureBytes=raw['probe']['estimatedTextureBytes'],maps=raw['probe']['textures'],
                         allocations=raw['probe']['estimatedAllocations'],assetBytes=info['assetBytes'],
                         bodyBytes=info['bodyBytes'],transferBytes=info['transferBytes'],ready=info['readyDraw'],
                         turns=raw['turns'],browser=raw['browser'],gpu=info['gpu'],build=raw['productionHash']))
    report = {}
    for k in rows[0]:
        a = [r[k] for r in rows]
        if k in ['run','build','configuration','view','gpu','browser']:
            continue
        method = (sum if k in ('over20','over33','longTasks','turns','frames')
                  else max if k in ('max','gpuMax') else statistics.mean if k=='fps' else statistics.median)
        report[k] = round(method(a),4) if None not in a else None
    return rows,report


def main():
    dest = OUT/sys.argv[1]
    paths = {'A':OUT/'original','B':dest,'C':dest}
    report = dict(validation=verify(paths),results={})
    rows = []
    for name,d in paths.items():
        for view in ['D','Walk']:
            runs,r = cell(name,view,d)
            rows.extend(runs)
            report['results'][name+'-'+view] = r
    for k in ['browser','gpu']:
        assert len({r[k] for r in rows})==1
        report[k] = rows[0][k]
    report['method'] = ('Mean run FPS, median run percentiles and counters, worst maximum and sums of '
                        'frames, turns, gaps and long tasks across three 60 s trials. Draws sampled every '
                        '15 draws including warm-up. Ready is navigation to first post-assets draw in fresh contexts.')
    with (dest/'runs.csv').open('x',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    (dest/'comparison.json').open('x').write(json.dumps(report,indent=2)+'\n')
    print('Verified',len(rows),'matched runs.',report['validation'])


if __name__=='__main__':
    main()
