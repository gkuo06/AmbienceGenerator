"""Combine the verified 3E run with cold navigations, trace and supplementary observations."""
import json
from pathlib import Path
from statistics import median
import sys

sys.dont_write_bytecode=True
from summarize import prior, read, labels
from timeline import discovery
from catalog import E, ROOT, sha, validate_release

VIEWS=['D','A','F','Aisle','Walk','Other','Table','Stone','Low','Detail','Cloth','Mid']


def visual():
    result={}
    online={k:read(E/(folder+'/'+k+'-capture.json')) for k,folder in
            [('A','baseline'),('B','baseline'),('C','release'),('D','static')]}
    for key in VIEWS:
        ref=online['B']['views'][key]['camera']
        sources={}
        for code,data in online.items():
            view=data['views'][key]
            assert ref['worldMatrix']==view['camera']['worldMatrix']
            assert ref['projectionMatrix']==view['camera']['projectionMatrix']
            assert data['colliders']==online['B']['colliders']
            folder={'C':'release','D':'static'}.get(code,'baseline')
            file=E/f'{folder}/{code}-{key}.png'
            assert sha(file)==view['sha256']
            sources[code]=dict(file=file.relative_to(ROOT).as_posix(),sha256=sha(file))
        origin=(E.parent/'phase2b3d/reference' if key in ('D','A','Walk')
            else E.parent/'phase2b3d1/reference' if key in ('F','Cloth','Detail') else E/'approved')
        for code,folder in [('X',origin),('Y',E/'reference')]:
            offline=read(folder/'renders.json')
            cam=offline['cameras'][key]
            m=ref['worldMatrix']
            delta=max(abs(m[i+4*j]*(-1 if n==1 else 1)-cam['matrix'][n][j]) for n,i in enumerate((0,2,1,3)) for j in range(4))
            assert delta<1e-6 and abs(12*ref['projectionMatrix'][5]-cam['lens'])<1e-5
            file=folder/f'Cycles-{key}.png'
            assert sha(file)==cam['sha256']
            sources[code]=dict(file=file.relative_to(ROOT).as_posix(),matrixError=delta,
                samples=offline['samples'],sha256=sha(file),edition=offline['masterSHA256'])
        result[key]=sources
    actual=online['C']['views']['D']['probe']['landmarks']
    for point,goal in zip(actual,[(573,87),(441,691),(785,583),(896,618)],strict=True):
        point['errorPx']=sum((a-b)**2 for a,b in zip(point['pixel'],goal))**.5
        assert point['errorPx']<2
    return dict(landmarks=actual,frames=result)


def appearance(frames):
    """Output-referred patches on the same camera. This cannot score photorealism."""
    from PIL import Image
    import numpy as np

    def pixels(file):
        with Image.open(file) as im:
            assert im.size==(1440,900)
            return np.array(im.convert('RGB'))

    def crop(img,rect):
        x,y,u,v=rect
        return img[y:v,x:u].astype(float)

    regions={'pier':[178,400,302,512],'upper brick':[442,343,649,398],
             'stair return':[1137,312,1267,422],'chair arm':[1303,577,1410,654],
             'rug':[1101,797,1359,876],'parquet':[650,802,752,863]}
    output={}
    for kind,entry in frames['D'].items():
        image=pixels(ROOT/entry['file'])
        output[kind]={key:round(float(np.median(crop(image,rect)@[.2126,.7152,.0722])),2)
                      for key,rect in regions.items()}

    seq=read(E/'motion/C-motion.json')['frames']
    assert len(seq)==16
    windows={'fire':[396,431,739,653],'above coffee':[881,568,912,605],
             'above coffee adjacent':[842,568,873,605],'upper trim':[462,110,596,145]}
    samples={k:[] for k in windows}
    for i,record in enumerate(seq):
        f=E/f'motion/C-{i}.png'
        assert record['sha256']==sha(f) and not record['static']
        if i:assert record['seconds']>seq[i-1]['seconds'] and record['at']>seq[i-1]['at']
        rgb=pixels(f)
        for key,rect in windows.items():
            samples[key].append(crop(rgb,rect))
    variability={}
    for k,x in samples.items():
        diff=np.ptp(np.stack(x),axis=0)
        variability[k]=dict(meanRange=round(float(diff.mean()),3),
                        pixelsAboveFive=int((diff.max(axis=2)>5).sum()),maximum=float(diff.max()))
    return dict(intervalSeconds=(seq[-1]['at']-seq[0]['at'])/1000,
        method='Median weighted sRGB code value in fixed upper-left rectangles [left,top,right,bottom), 0-255. Changes in artwork, view transforms and lighting all affect these patches. Motion measures channel range across 16 live frames. Local firelight also varies.',
        regions=regions,medians=output,motionRectangles=windows,motion=variability,
        wide={p:sha(E/('wide/'+p)) for p in ('C-D.png','C-D2.png')})


def main():
    results=read(E/'qualified/benchmark.json')
    rough=read(E/'benchmark.json')
    results.update(phase='2B.3E',status='CONDITIONALLY APPROVE',secondMachine='Pending',
        modes=labels,visual=visual(),comparison='A original, B expanded, C fireside, D still, X approved 3C, Y corrected 3E Cycles',
        preliminary=dict(groups=rough['groups'],index=rough['machine']['productionHash'],outliers=rough['outliers'][:5]),
        placements=read(E/'release/supports.json'),verification=read(E/'verification.json'))
    results['appearance']=appearance(results['visual']['frames'])
    index=results['machine']['productionHash']
    assert sha(ROOT/'dist/index.html')==index
    results['release']=validate_release()
    assert results['release']==read(E/'release.json')
    results['cold']={}
    for k,folder in [('B','cold'),('C','release'),('D','static')]:
        t=read(E/f'{folder}/{k}-cold.json')
        assert t['productionHash']==index and not t['headless'] and t['powerSupply']=='Online'
        info=t['info']
        results['cold'][k]=dict(readyMs=info['readyDraw'],decoder=info['hearth']['loading'],
            layer=info['hearth'].get('detail'),transfers=info['resources'])
    results['resolution']={}
    for resolution in ['1280x720','1920x1080']:
        rows={}
        for t in sorted((E/resolution).glob('*.json')):
            run=read(t)
            assert not run['headless'] and run['productionHash']==index
            assert run['powerSupply']=='Online' and run['benchmark']['elapsedMs']>=12000
            rows[t.stem[:-2]]=prior.values(run)
        assert len(rows)==6
        results['resolution'][resolution]=rows
    trace=E/'trace/C-Walk-2.json'
    t=read(trace)
    assert t['productionHash']==index
    tr=t['trace']
    results['trace']=dict(path=trace.relative_to(ROOT).as_posix(),lost=tr['lost'],calibrated=tr['calibrated'],
        driftMs=tr['driftMs'],events=discovery(trace,t) if not tr['lost'] and tr['calibrated'] else [],
        gl=tr['probe']['api'],requests=tr['probe']['newResources'],gaps=sorted(tr['gaps'],key=lambda q:-q['ms'])[:3])
    cadence=read(E/'cadence/D-D-1.json')
    assert cadence['productionHash']==index and cadence['powerSupply']=='Online'
    assert not cadence['headless'] and cadence['benchmark']['mode']=='seated'
    results['cadence']={'observed':cadence['cadence']['summary'],'reference':prior.values(cadence)}
    run=read(E/'isolate/cost.json')
    samples=run['samples']
    assert run['productionHash']==index and len(samples)==9
    results['costs']={}
    for i in [1,3,5,7]:
        sample=samples[i]
        controls=[samples[j]['gpu']['median'] for j in [i-1,i+1]]
        removed=sample['gpu']['median']
        results['costs'][sample['condition']]=dict(changes=sample['changes'],controlsMs=controls,
            disabledMs=removed,differenceMs=median(controls)-removed)
    soak=read(E/'endurance/soak.json')
    assert soak['powerSupply']=='Online' and soak['finishedPower']==results['machine']['power']
    assert soak['productionHash']==index and soak['duration']==60000 and len(soak['points'])==15
    results['endurance']=dict(points=soak['points'],start=soak['createdUTC'],powerSupply=soak['powerSupply'],
        stable={k:sorted({p[k] for p in soak['points']}) for k in ('textures','geometries','requests','nodes','documents','jsEventListeners')},
        heapMiB=[p['usedSize']/1048576 for p in soak['points']])
    evidence=[*sorted(f for f in E.rglob('*.json') if f.name not in ['audit-check.json','evidence.json']),
              *sorted(E.rglob('*.ndjson.gz')),*sorted(E.rglob('*.csv'))]
    results['checksums']={p.relative_to(ROOT).as_posix():sha(p) for p in evidence}
    assert not any('onedrive' in p.lower() for p in results['checksums'])
    target=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'Winter-Cafe-Technical-Audit-Phase-2B.3E.json'
    with target.open('x',encoding='utf8') as f:
        json.dump(results,f,indent=2)
        f.write('\n')
    print('Verified',len(evidence),'evidence files,',len(results['visual']['frames']),'views and',len(results['rows']),'release trials')


if __name__=='__main__':main()
