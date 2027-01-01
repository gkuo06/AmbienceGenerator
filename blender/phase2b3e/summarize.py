"""Validate a complete AC run and aggregate without dropping inconvenient frames."""
import csv
import sys
import json
from pathlib import Path
from itertools import product
from statistics import median
from datetime import datetime

sys.dont_write_bytecode=True
sys.path.append(str(Path(__file__).resolve().parents[1]/'phase2b3d1'))
import importlib.util

# Keep the original summary rules for CPU, GPU, draw averages and tail counts.
spec=importlib.util.spec_from_file_location('resource_stats', Path(__file__).resolve().parents[1]/'phase2b3d1/summarize.py')
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
read=prior.read
labels={'B':'expanded','C':'fireside','D':'still'}


def table(file,items):
    with file.open('x',newline='',encoding='utf8') as stream:
        writer=csv.DictWriter(stream,fieldnames=items[0])
        writer.writeheader()
        writer.writerows(items)


def analyze(folder):
    raw=[read(folder/f'{k}-{mode}-{n}.json') for k,mode,n in product(labels,['D','Walk'],[1,2,3])]
    power=read(folder.parent/'power.json')
    assert len(power['conditions'])==18
    assert all(d['power']=='Online' for d in power['conditions'].values()),'Preserve and repeat any interrupted trials'
    first=raw[0]
    keys='cpu browser commit release productionHash size ratio duration power powerSupply system logicalCores ram sourceDirty assetVersion headless backgroundDesktop'.split()
    machine={k:first[k] for k in keys}
    machine.update(gpu=first['info']['gpu'],formats=first['info']['inventory']['extensions'],
        quality=first['info']['quality'],started=first['createdUTC'],display=read(folder.parent/'display.json'))
    rows,events=[],[]
    warm={}
    start=datetime.fromisoformat(first['createdUTC'])
    for t in raw:
        k=t['variant']
        info=t['info']
        b=t['benchmark']
        assert all(t[field]==first[field] for field in keys)
        assert not t['headless'] and t['backgroundDesktop'] and not b['uncapped']
        assert t['powerSupply']=='Online' and info['gpu']==machine['gpu']
        assert info['quality']=='balanced' and abs(info['ratio']-1)<1e-6 and abs(info['dpr']-1)<1e-6
        assert (b['width'],b['height'],b['warmup'])==(1440,900,180) and b['elapsedMs']>=60000
        assert (t['mode']=='D' and t['before']['seat']=='D') or (t['mode']=='Walk' and t['turns']>=10)
        assert not t['collisions'] and info['hearth']['state']==labels[k] and info['fireplace']=='authored'
        pieces={a['name']:a for a in info['inventory']['parts']}
        assert len(pieces)==4 and pieces['Fen']['geometry']==pieces['Fauteuil']['geometry']
        for slot in ('map','normalMap','metalnessMap','roughnessMap','emissiveMap'):
            assert len({a['bindings'][slot] for a in pieces.values()})==1
        assert len({a['bindings']['lightMap'] for a in pieces.values()})==3
        row=prior.values(t)
        key=f"{k}-{t['mode']}-{t['round']}"
        row.update(source=key+'.json',layerMs=info['hearth'].get('detail',{}).get('ms',0))
        timing=power['conditions'][key]
        row['startUTC']=timing['timingUTC']
        rows.append(row)
        for event in b['gaps']['events']:
            age=(datetime.fromisoformat(row['startUTC'])-start).total_seconds()
            age+=(event['timestamp']-b['gaps']['firstTimestamp']+3000)/1000
            events.append(dict(run=key,secondsFromStartApprox=age,**event))
    rows.sort(key=lambda r:r['startUTC'])
    groups={}
    for k in labels:
        same=[r for r in rows if r['mode']==k]
        warm[k]=dict(first=same[0]['ready'],laterMedian=median(r['ready'] for r in same[1:]),
                     decoder=median(r['decoderMs'] for r in same[1:]),newMaps=median(r['layerMs'] for r in same[1:]))
        for view in ('D','Walk'):
            reduced=[{i:v for i,v in r.items() if i!='startUTC'} for r in same if r['view']==view]
            groups[k+'-'+view]=prior.combine(reduced)
    table(folder/'trials.csv',rows)
    return dict(machine=machine,rows=rows,groups=groups,load=warm,
        outliers=sorted(events,key=lambda r:-r['ms'])[:20],
        definitions=dict(fps='Total samples / total measured seconds',timing='Median of three trial quantiles, worst is maximum, counts summed.',
            texture='Estimated material residency including mip levels, excluding render targets and driver overhead.',
            transfer='Local HTTP transfer including headers in each isolated context.',
            warm='Median of the last five navigations for that mode within the same Chromium process, each with a new context.',
            clock='Outlier age estimated from trial timing and page timestamps. Use calibrated trace for attribution.'))


if __name__=='__main__':
    result=analyze(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x',encoding='utf8') as out:
        json.dump(result,out,indent=2)
        out.write('\n')
    for k,g in result['groups'].items():
        print(k,*(round(g[i],3) if g[i]!=None else None for i in ['fps','p99','gpu','cpu','over33','worst','calls','triangles','memory','transfer']))
