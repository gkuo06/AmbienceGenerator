"""Recompute timing results from one private-desktop campaign. No network access."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
import json

MIB=1048576
def read(file):
    return json.loads(file.read_bytes())

def write(file,data):
    with file.open('x',encoding='utf8',newline='\n') as stream:
        json.dump(data,stream,indent=2,ensure_ascii=False,allow_nan=False)
        stream.write('\n')

def row(root,path):
    trial=read(path)
    b=trial['benchmark']
    info=trial['info']
    if trial['headless'] or not trial['backgroundDesktop'] or trial['powerSupply']!='Online' or trial['finishedSupply']!='Online':
        raise ValueError(f'Invalid environment in {path}')
    if trial['collisions'] or not b['gpuMs'] or b['uncapped']:
        raise ValueError(f'Invalid measurement in {path}')
    if path.parent.name=='trials':
        assert b['width']==1440 and b['height']==900 and abs(info['dpr']-1)<1e-6 and info['ratio']==1
        assert b['quality']=='balanced' and b['elapsedMs']>=60000 and b['seatedRate']==60
        assert info['runtime']['stage']=='ready' and not trial['end']['runtime']['changes']
        if trial['mode']!='Walk':
            # The custom poses use the seated scheduler, irrespective of the generic seat label.
            match=read(root/'release'/'B-capture.json')['views'][trial['mode']]['camera']
            for field in ('worldMatrix','projectionMatrix'):
                assert trial['camera'][field]==b['pose'][field]==match[field],field
    gaps=b['gaps']
    result=dict(tag=path.parent.name,variant=trial['variant'],view=trial['mode'],round=trial['round'],
                file=path.relative_to(root).as_posix(),sha256=sha256(path.read_bytes()).hexdigest(),
                preset=info['quality'],size=[b['width'],b['height']],seconds=b['elapsedMs']/1000,
                samples=b['frameMs']['samples'],fps=b['fps'],median=b['frameMs']['median'],p95=b['frameMs']['p95'],
                p99=b['frameMs']['p99'],worst=b['frameMs']['max'],cpu=b['cpuMs']['median'],cpu95=b['cpuMs']['p95'],
                gpu=b['gpuMs']['median'],gpu95=b['gpuMs']['p95'],gpuSamples=b['gpuMs']['samples'],
                calls=trial['calls']['mean'],maxCalls=trial['calls']['max'],
                triangles=trial['triangles']['mean'],maxTriangles=trial['triangles']['max'],
                textures=b['textures'],geometry=b['geometries'],residency=info['inventory']['bytes'],body=info['bodyBytes'],
                ready=info['readyDraw'],turns=trial['turns'],over20=gaps['over20ms'],over33=gaps['over33_3ms'],
                power=trial['finishedSupply'],steps=trial['end']['runtime']['changes'])
    if gaps['events']:
        result['longest']=max(gaps['events'],key=lambda g:g['ms'])
    return result

def groups(rows):
    cases=defaultdict(list)
    for r in rows:cases[r['variant']+'-'+r['view']].append(r)
    out={}
    for k,series in cases.items():
        d=out[k]={'runs':len(series),'size':series[0]['size'],'preset':series[0]['preset']}
        if any(r['size']!=d['size'] or r['preset']!=d['preset'] for r in series):
            raise ValueError('Mixed render settings for '+k)
        for field in ('fps','median','p95','p99','worst','cpu','cpu95','gpu','gpu95','calls',
                      'maxCalls','triangles','maxTriangles','textures','geometry','residency','body','ready'):
            d[field]=round(median(record[field] for record in series),4)
        for field in ('samples','gpuSamples','over20','over33','turns'):
            d[field]=sum(row[field] for row in series)
        d['maxInterval']=round(max(r['worst'] for r in series),4)
        for field in ('p99','gpu','gpu95','fps'):
            d[field+'Series']=[round(row[field],4) for row in series]
    return out

def machine(root):
    sample=None
    records=[]
    for tag in ['smoke','trials','isolates','settings','native','trace','close-trace','control-trace']:
        for path in sorted((root/tag).glob('*-*-*.json')):
            raw=read(path)
            if not sample:sample=raw
            for key in ('commit','productionHash','cpu','browser','assetVersion','power'):
                if sample[key]!=raw[key]:raise ValueError((key,path))
            assert raw['info']['gpu']==sample['info']['gpu']
            records.append(row(root,path))
    if not sample:raise ValueError('No measurements')
    info=sample['info']
    return dict(schema=1,edition='2B.3G.1',commit=sample['commit'],dirty=sample['sourceDirty'],
                productionHash=sample['productionHash'],assetVersion=sample['assetVersion'],cpu=sample['cpu'],
                browser=sample['browser'],gpu=info['gpu'],system=sample['system'],dpr=info['dpr'],
                extensions=info['inventory']['extensions'],power=sample['power'],display=read(root/'display.json'),
                trials=records,startup=startup(root/'boot'),traces=traces(root),
                widescreen=groups([r for r in records if r['tag']=='native']),
                diagnostics=groups([r for r in records if r['tag'] in ['isolates','settings']]),
                groups=groups([r for r in records if r['tag']=='trials']))

def peak(data):
    # Pair by GPU object identity and use the requested mip count converted to GLsizei.
    # A 192-pixel plate is also used elsewhere. The compact west versions are identified
    # by their deletion at the matching promotion mark, not by resolution alone.
    storage=data['storage']
    marks=data['marks']
    events=[]
    for key,n in [('grain',192),('fond',384)]:
        lo,hi=[marks['cafe:'+op+key] for op in ['upload:','uploaded:']]
        drops=[r for r in storage if 'released' in r and lo<=r['time']<=hi]
        removed={d['released']:d['time'] for d in drops}
        old,=[r for r in storage if r.get('id') in removed and r.get('width')==n and r.get('height')==n]
        new,=[r for r in storage if 'id' in r and lo<=r['time']<=hi and r['mark']=='cafe:upload:'+key]
        assert old['id']!=new['id'] and new['time']<=removed[old['id']]
        for rec in (old,new):
            w,h=rec['width'],rec['height']
            total=0
            for _ in range(int(rec['levels'])):
                if rec['format'] in [0x8058,0x8c43]:total+=w*h*4
                elif rec['format'] in [0x8e8c,0x8e8d,0x93b0,0x93d0,0x83f3,0x9278,0x9279]:total+=((w+3)//4)*((h+3)//4)*16
                else:raise ValueError('Unqualified GPU block format '+str(rec['format']))
                w,h=max(1,w//2),max(1,h//2)
            events.append((storage.index(rec),key,total))
            if rec is old:events.append((storage.index(next(d for d in drops if d['released']==rec['id'])),key,-total))
    size=high=0
    for _,key,value in sorted(events):
        size+=value
        high=max(high,size)
    return dict(estimatedPeak=high,resident=size,sequence=sorted(events))

def startup(folder):
    profiles=defaultdict(list)
    for path in sorted(folder.glob('*.json')):
        record=read(path)
        assert record['powerSupply']=='Online' and not record['headless'] and record['backgroundDesktop']
        assert record['profile']['stage']=='ready'
        assert record['v'] in ['B','W'] and record['state']=='progressive'
        resources=[r['path'] for r in record['resources'] if r['path'].startswith('/assets/')]
        assert len(resources)==len(set(resources)), 'Repeated requests in '+str(path)
        selected=[x for x in resources if x.startswith('/assets/west')]
        assert len(selected)==(6 if record['v']=='W' else 0), selected
        row=dict(interactive=record['early'],readyDraw=record['end'],essential=record['essential'],
                 body=record['total'],transfer=record['received'],sha256=sha256(path.read_bytes()).hexdigest())
        if selected:
            row.update(peak(record))
        profiles[record['v']+'-'+record['scenario']].append(row)
    output={}
    for key,series in profiles.items():
        result=dict(runs=len(series),interactiveSeries=[round(r['interactive'],2) for r in series])
        for field in ['interactive','readyDraw','essential','body','transfer']:
            result[field]=round(median(r[field] for r in series),3)
        if 'estimatedPeak' in series[0]:
            result['peaks']=[r['estimatedPeak'] for r in series]
            result['resident']=[r['resident'] for r in series]
        output[key]=result
    return output

def traces(root):
    records={}
    for sub in ['trace','close-trace','control-trace']:
        for path in (root/sub).glob('*.json'):
            trial=read(path)
            if 'trace' not in trial:continue
            data=trial['trace']
            gaps=sorted(data['gaps'],key=lambda v:-v['ms'])
            timing=cadence(path.with_suffix('.ticks.json.gz'),trial['benchmark'])
            records[trial['variant']+'-'+trial['mode']]=dict(cadence=timing,calibrated=data['calibrated'],lost=data['lost'],driftMs=data['driftMs'],
                probe={k:data['probe'][k] for k in ['api','visibility','newResources']},
                maxMs=trial['benchmark']['frameMs']['max'],p99=trial['benchmark']['frameMs']['p99'],
                events=len(gaps),longTasks=trial['longTasks'][:4],longest=gaps[:1])
    return records

def cadence(path,b):
    """Describe each flagged draw relative to observed requestAnimationFrame callbacks."""
    import gzip
    times=json.loads(gzip.decompress(path.read_bytes()))
    anchor=b['gaps']['firstTimestamp']
    end=anchor+b['elapsedMs']
    series=zip(times[::3],times[1::3],times[2::3])
    last=None
    previous=None
    intervals=[]
    frames=[]
    ticks=[]
    for t,now,draw in series:
        if t<anchor-.01 or t>end+.01:continue
        if last is not None:
            ticks.append(t-last)
            intervals.append(t-last)
        if previous is not None and draw!=previous[2]:
            frames.append((t-previous[0],len(ticks),max(ticks),now-previous[1]))
            ticks.clear()
        if previous is None or draw!=previous[2]:previous=(t,now,draw)
        last=t
    if not frames:raise ValueError(path)
    slow=[r for r in frames if r[0]>20]
    def counts(records):
        from collections import Counter
        return dict(Counter(r[1] for r in records))
    return dict(callbacks=len(intervals),medianCallbackMs=round(median(intervals),3),
                observed=len(frames),expected=b['frameMs']['samples'],ticksPerDraw=counts(frames),
                over20=len(slow),ticksPerSlowDraw=counts(slow),
                over20WithCallbackGap=sum(r[2]>20 for r in slow),
                worstMs=round(max(r[0] for r in frames),3))
