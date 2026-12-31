"""Combine the power-qualified hardware matrix, diagnostics and offline checks. Keep all raw evidence."""
import hashlib
import sys
from pathlib import Path
import json
from statistics import median
from timeline import report
from summarize import read, values, MB, ORDER

ROOT=Path(__file__).resolve().parents[2]
E=ROOT/'artifacts/phase2b3d1'
TITLE='Winter-Cafe-Technical-Audit-Phase-2B.3D.1'


def readframe(folder,prefix,id):
    frame=read(folder/(prefix+'-capture.json'))['views'][id]
    p=folder/(prefix+'-'+id+'.png')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==frame['sha256'],p
    return frame


def cameras():
    refs=[('baseline',k) for k in 'ABC']+[('final',k) for k in 'DE']
    if (E/'chair-check/H-capture.json').exists():
        refs.append(('chair-check','H'))
    expected=read(E/'baseline/C-capture.json')
    assert len(expected['colliders'])==79
    errors=[]
    for folder,k in refs:
        record=read(E/folder/(k+'-capture.json'))
        assert record['colliders']==expected['colliders']
        for pose,actual in zip(expected['cameras']['views'],record['cameras']['views'],strict=True):
            for item in ('id','worldMatrix','projectionMatrix'):
                assert pose[item]==actual[item]
        for key,baseline in expected['views'].items():
            current=readframe(E/folder,k,key)
            for item in ('worldMatrix','projectionMatrix','resolution'):
                assert baseline['camera'][item]==current['camera'][item],(k,key,item)
            if key=='D':
                for marker,(x,y) in zip(current['probe']['landmarks'],[(573,87),(441,691),(785,583),(896,618)],strict=True):
                    a,b=marker['pixel']
                    errors.append(((a-x)**2+(b-y)**2)**.5)
    assert max(errors)<2
    cycles={}
    for key,frame in expected['views'].items():
        base=E if key not in ('A','D','Walk') else E.parent/'phase2b3d'
        render=read(base/'reference/renders.json')
        assert render['masterSHA256']==read(E/'release.json')['source']
        cam=render['cameras'][key]
        assert hashlib.sha256((base/f'reference/Cycles-{key}.png').read_bytes()).hexdigest()==cam['sha256']
        mat=frame['camera']['worldMatrix']
        converted=[[mat[i+4*j]*s for j in range(4)] for i,s in [(0,1),(2,-1),(1,1),(3,1)]]
        err=max(abs(x-y) for row,col in zip(converted,cam['matrix']) for x,y in zip(row,col))
        assert err<1e-6 and abs(12*frame['camera']['projectionMatrix'][5]-cam['lens'])<1e-5
        cycles[key]=dict(samples=render['samples'],error=err)
    alternatives={}
    for label in ['1280x720','1920x1080']:
        w,h=map(int,label.split('x'))
        for k in 'CDE':
            for key,baseline in expected['views'].items():
                shot=readframe(E/label,k,key)['camera']
                assert shot['resolution']==dict(width=w,height=h)
                assert shot['worldMatrix']==baseline['camera']['worldMatrix']
                original=baseline['camera']['projectionMatrix']
                assert shot['projectionMatrix'][1:]==original[1:]
                assert abs(shot['projectionMatrix'][0]*w/h-original[5])<1e-6
        alternatives[label]=dict(mode='CDE',images=3*len(expected['views']))
    return dict(frameSets=len(refs),secondary=alternatives,views=list(expected['views']),landmarkPixelsMax=max(errors),
                poses=6,colliders=79,cycles=cycles)


def estimates(s):
    g=s['groups']
    q=g['E-D']
    surface=6+2/3 # two 2K x 1K, one 1K x 512 BC7 and a small RGBA8 emissive
    shelf=q['memory']-g['H-D']['memory']
    chair=g['H-D']['memory']-g['D-D']['memory']
    placements=8
    bayCost=q['payload']-g['H-D']['payload']
    furnitureCost=g['H-D']['payload']-g['D-D']['payload']
    # 3B books / remaining book count expressed as 77-book bays.
    equivalents=(1321-83-77)/77
    scenarios=[]
    for label,scale,groups,density,otherMiB,otherDraws,otherTris in [
          ('lean',placements,2,.25,12,15,45000),('dense',16,4,.60,36,35,120000)]:
        # Separate furniture families plus allowance for the bar and miscellaneous details.
        mem=q['memory']+scale*shelf+groups*surface+37*density*chair+32+otherMiB
        extraTris=scale*5512+37*(3000 if label=='lean' else 6000)+(80000 if label=='lean' else 120000)+otherTris
        gross=g['E-Walk']['peakTriangles']+extraTris
        grossCalls=g['E-Walk']['peakCalls']+placements+(12 if label=='lean' else 37)+(12 if label=='lean' else 20)+otherDraws
        transfer=q['transfer']+bayCost*scale+groups*3.72+37*density*furnitureCost+(12 if label=='lean' else 25)
        scenarios.append(dict(scenario=label,additionalBayEquivalents=scale,surfaceFamilies=groups,
                lightFraction=density,otherMiB=otherMiB,otherDraws=otherDraws,otherTriangles=otherTris,
                estimatedMiB=mem,grossTriangles=gross,grossDraws=grossCalls,allAtOnceMiB=transfer))
    return dict(booksRemainingEquivalent=equivalents,scenarios=scenarios,assumptions=[
       '8 remaining physical cases. Dense case uses 16 measured east-bay equivalents for books and light texels.',
       '24 dining chairs, 4 stools and 9 tables. Per item 3000 or 6000 triangles plus 25% or 60% of chair light cost.',
       '2 or 4 more 6.67 MiB atlas families, 3.72 MiB encoded per family. Bar 32 MiB with 80k to 120k triangles, 12 to 20 draws.',
       '12 or 37 draws for furniture with batching. 8 bay draws. Other props consume the stated allowances.',
       '12 or 25 MiB transfer allowance for the bar, non-repeated mesh data and miscellaneous props.',
       'Additions to measured peak walk, no credit for displaced primitives or culling. No room FPS extrapolation.'])


def qualify():
    s=read(E/'matched.json')
    # Excluded windows must be accounted for by one replacement of the same configuration and route.
    affected={(x['values']['mode'],x['values']['view']):x['source'] for x in s['excluded']}
    kept={r['source'] for r in s['trials']}
    repeated={(r['mode'],r['view']):r['source'] for r in s['trials'] if r['source'].startswith('repeat/')}
    assert len(affected)==len(s['excluded'])==len(repeated) and affected.keys()==repeated.keys()
    assert len(kept)==len(s['trials'])==36 and not kept.intersection(affected.values())
    s['replacements']={affected[k]:repeated[k] for k in affected}
    s['machine']['display']=read(E/'display.json')
    s['qualification']='Second physical computer pending'
    s['cameras']=cameras()
    assert s['cameras']['frameSets']==6
    s['placement']=read(E/'physical/validated/placement.json')
    s['release']=read(E/'release.json')
    s['visual']=read(E/'compare/metrics.json')
    s['options']=read(E/'options/metrics.json')
    s['projection']=estimates(s)
    s['verification']=read(E/'verification.json')
    s['trialFiles']='artifacts/phase2b3d1/'
    cold={}
    for k in ORDER:
        r=read(E/'cold'/f'{k}-cold.json')
        info=r['info']
        assert r['productionHash']==s['machine']['productionHash']
        cold[k]=dict(ready=info['readyDraw'],supply=r['powerSupply'],transfer=info['transferBytes']/MB,
                     loading=info['hearth'].get('loading'))
    s['cold']=cold
    # Browser-process launches one and two start with A and B respectively.
    # Keep both in frame statistics. Split their navigation cost from warm processes.
    fresh=['primary/A-D-1.json','repeat/B-D-1.json']
    s['loading']={'processFirst':fresh,'warmProcess':{}}
    for k in ORDER:
        data=[t for t in s['trials'] if t['mode']==k and t['source'] not in fresh]
        item=dict(contexts=len(data),firstDrawMs=median(t['ready'] for t in data))
        if k in 'DHE':
            for key in ['decoderMs','surfacesMs','installMs']:
                item[key]=median(t[key] for t in data)
        s['loading']['warmProcess'][k]=item
    s['diagnostics']={folder:[values(read(file)) for file in sorted((E/folder).glob('*-1.json'))]
                     for folder in ['1280x720','1920x1080','uncapped']}
    s['timeline']=report(E)
    assert s['timeline']==read(E/'timing-evidence.json')
    s['secondaryRecheck']=[values(read(file)) for file in sorted((E/'1080-check').glob('*-1.json'))]
    s['secondaryObserved']=[values(read(file)) for file in sorted((E/'1080-observed').glob('*-1.json'))]
    assert len(s['secondaryRecheck'])==len(s['secondaryObserved'])==6
    s['gpuLoad']={'reverse30s':read(E/'1080-check/utilization.json'),'reverse12s':read(E/'monitor1080.json'),
        'note':'3D engine counters, integer percentages, nonzero samples. Recent Chromium by process start time. Anonymous adapter indices are local to each series.'}
    s['additionalPower']=read(E/'diagnostic-power.json')
    assert all(read(path)['productionHash']==s['machine']['productionHash']
               for folder in ('1280x720','1920x1080','1080-check','1080-observed','uncapped','trace','still-trace')
               for path in (E/folder).glob('*-[12].json'))
    s['grazing']={'degrees':[], 'hashes':{}}
    tracks=read(E/'grazing/poses.json')['records']
    assert len(tracks['E'])==16
    s['grazing']['degrees']=[c['angle'] for c in tracks['E']]
    for k in 'CDE':
        for t,u in zip(tracks['E'],tracks[k],strict=True):
            for key in ('projectionMatrix','worldMatrix'):
                assert t['camera'][key]==u['camera'][key]
        s['grazing']['hashes'][k]=hashlib.sha256((E/'grazing'/f'{k}-grazing.png').read_bytes()).hexdigest()
    s['trace']=[]
    for f in [*sorted((E/'trace').glob('*.json')),E/'still-trace/A-D-2.json']:
        t=read(f)
        v=t['trace']
        s['trace'].append(dict(file=str(f.relative_to(E).as_posix()),frames=values(t),calibrated=v['calibrated'],loss=v['lost'],
            calibrationDrift=v['driftMs'],visibility=v['probe']['visibility'],hostDelays=v['drift'],assets=v['probe']['newResources'],calls=v['probe']['api'],
            callbacks=v['probe']['frames'],gaps=v['gaps']))
    soak=read(E/'endurance/soak.json')
    assert len(soak['points'])==15 and soak['productionHash']==s['machine']['productionHash']
    assert soak['points'][-1]['at']>=900000
    s['soak']=soak['points']
    s['soakPower']=dict(source=soak['powerSupply'],start=soak['power'],finish=soak['finishedPower'])
    assert len(s['diagnostics']['1280x720'])==len(s['diagnostics']['1920x1080'])==6
    assert len(s['diagnostics']['uncapped'])==2
    assert len(s['trace'])==3
    assert not s['placement']['failed'] and not s['placement']['intersections']
    return s


if __name__=='__main__':
    result=qualify()
    destination=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/(TITLE+'.json')
    with destination.open('x',encoding='utf8') as f:
        json.dump(result,f,indent=2,ensure_ascii=False,allow_nan=False)
        f.write('\n')
    print(destination,result['cameras'])
