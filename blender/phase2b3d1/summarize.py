"""Summarize only complete hardware trials. A fresh destination prevents accidental evidence replacement."""
import csv
import json
import sys
from pathlib import Path
from statistics import median
from itertools import product

MB=1024**2
ORDER='ABCDHE'
POSES=['D','Walk']
LABELS=dict(A='original',B='geometry',C='baked',D='optimized',H='chair',E='expanded')


def read(file):
    return json.loads(file.read_text(encoding='utf8'))


def values(t):
    b=t['benchmark']
    info=t['info']
    r=t['probe']
    loading=info['hearth'].get('loading',{})
    inventory=info['inventory']
    rsrc=info['resources']
    return dict(mode=t['variant'],view=t['mode'],trial=t['round'],ms=b['elapsedMs'],samples=b['frameMs']['samples'],
        fps=b['fps'],median=b['frameMs']['median'],p95=b['frameMs']['p95'],p99=b['frameMs']['p99'],
        worst=b['frameMs']['max'],over20=b['gaps']['over20ms'],over33=b['gaps']['over33_3ms'],
        cpu=b['cpuMs']['median'],cpu95=b['cpuMs']['p95'],cpu99=b['cpuMs']['p99'],cpuMax=b['cpuMs']['max'],
        gpu=(b['gpuMs'] or {}).get('median'),gpu95=(b['gpuMs'] or {}).get('p95'),gpu99=(b['gpuMs'] or {}).get('p99'),
        gpuMax=(b['gpuMs'] or {}).get('max'),calls=t['calls']['mean'],triangles=t['triangles']['mean'],
        peakCalls=t['calls']['max'],peakTriangles=t['triangles']['max'],geometries=b['geometries'],textures=b['textures'],
        sceneGeometries=r['geometries'],sceneMaterials=r['materials'],sceneTextures=r['estimatedAllocations'],
        memory=r['estimatedTextureBytes']/MB,includingPoints=inventory['bytes']/MB,
        placed=r['triangles'],transfer=info['transferBytes']/MB,payload=info['bodyBytes']/MB,
        decoderKiB=sum(x['bytes'] for x in rsrc if 'basis_transcoder' in x['name'])/1024,
        decoderMs=loading.get('decoderMs'),surfacesMs=loading.get('surfacesMs'),installMs=loading.get('installMs'),
        ready=info['readyDraw'],turns=t['turns'],longTasks=len(t['longTasks']))


def combine(rows):
    total=sum(r['ms'] for r in rows)
    result={}
    for key in rows[0]:
        if key in ('mode','view','trial','source'):
            continue
        data=[r[key] for r in rows if r[key]!=None]
        if not data:
            result[key]=None
        elif key in ('over20','over33','ms','samples','longTasks'):
            result[key]=sum(data)
        elif key in ('worst','cpuMax','gpuMax','peakCalls','peakTriangles'):
            result[key]=max(data)
        else:
            result[key]=median(data)
    result['fps']=result['samples']*1000/total
    result.update(worstP99=max(r['p99'] for r in rows),runs=len(rows))
    for threshold in ['over20','over33']:
        result[threshold+'PerMinute']=60000*result[threshold]/total
    return result


def run(folder,*,records=None):
    raw=records if records is not None else [read(folder/f'{k}-{mode}-{n}.json') for k,mode,n in product(ORDER,POSES,[1,2,3])]
    reference=raw[0]
    fields=['cpu','browser','commit','release','productionHash','size','ratio','duration','power','powerSupply',
            'system','logicalCores','ram','sourceDirty','assetVersion','headless','backgroundDesktop']
    machine={k:reference[k] for k in fields}
    machine.update(gpu=reference['info']['gpu'],formats=reference['info']['inventory']['extensions'],
                   quality=reference['info']['quality'],started=reference['createdUTC'])
    display=folder.parent/'display.json'
    if display.is_file():
        machine['display']=read(display)
    rows=[]
    gaps=[]
    for t in raw:
        b=t['benchmark']
        mode=t['variant']
        view=t['mode']
        info=t['info']
        assert all(t[k]==reference[k] for k in fields)
        assert not t['headless'] and t['backgroundDesktop'] and not b['uncapped']
        assert b['width']==1440 and b['height']==900 and b['warmup']==180 and b['elapsedMs']>=60000
        assert info['gpu']==machine['gpu'] and info['quality']=='balanced' and abs(info['ratio']-1)<1e-5
        assert not t['collisions'] and (view=='D' or t['turns']>=10)
        assert info['hearth']['state']==LABELS[mode] and info['fireplace']=='authored'
        assert (view=='D' and t['before']['seat']=='D') or (view=='Walk' and t['before']['mode']=='walking')
        if mode in 'DHE':
            parts=info['inventory']['parts']
            assert len(parts)==dict(D=2,H=3,E=4)[mode]
            if mode in 'HE':
                assert parts[0]['geometry']==parts[2]['geometry']
                assert len({m['bindings']['lightMap'] for m in parts})==len(parts)-1
            for attr in ('map','normalMap','emissiveMap','roughnessMap','metalnessMap'):
                assert len({m['bindings'][attr] for m in parts})==1
        row=values(t)
        row['source']=t.get('file',f"{mode}-{view}-{t['round']}.json")
        rows.append(row)
        for event in b['gaps']['events']:
            gaps.append(dict(mode=mode,view=view,trial=t['round'],source=row['source'],**event))
    groups={k+'-'+view:combine([r for r in rows if r['mode']==k and r['view']==view])
            for k,view in product(ORDER,POSES)}
    deltas={}
    for left,right in [('A','C'),('A','D'),('C','D'),('D','H'),('H','E'),('D','E')]:
        for view in POSES:
            a,b=groups[left+'-'+view],groups[right+'-'+view]
            deltas[right+' minus '+left+' '+view]={k:b[k]-a[k] for k in a if a[k]!=None and b[k]!=None}
    baseline,old,new=[groups[v+'-D']['memory'] for v in 'ACD']
    return dict(schema=1,machine=machine,labels=LABELS,units='MiB, milliseconds, KiB for decoder payload',
        method='Pooled FPS. Median run percentile and resource counts, maximum peaks, summed events. Memory estimates exclude driver allocations and render targets.',
        savedMiB=old-new,savedFraction=(old-new)/(old-baseline),groups=groups,deltas=deltas,
        trials=rows,gaps=sorted(gaps,key=lambda t:-t['ms']))


if __name__=='__main__':
    folder,dest=map(Path,sys.argv[1:])
    data=run(folder)
    with dest.open('x',encoding='utf8') as f:
        json.dump(data,f,indent=2,ensure_ascii=False)
        f.write('\n')
    with dest.with_suffix('.csv').open('x',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=data['trials'][0])
        writer.writeheader()
        writer.writerows(data['trials'])
    print('Verified',len(data['trials']),'trials. Saved',round(data['savedMiB'],2),'MiB.')
