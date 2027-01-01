"""Audit the actual run inventory, validate matched conditions and retain each observation."""
import datetime
import hashlib
import json
import statistics as s
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from benchmark import main_duty, processor

R = Path(__file__).resolve().parents[2]
F = R/'artifacts/phase2b3f'
EDITION = R/'public/assets/hearth/phase2b3f/v1'
TARGET = R/'Winter-Cafe-Technical-Audit-Phase-2B.3F.json'
M = 1024**2
med = s.median

def read(path):
    return json.loads((F/path).read_bytes())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def release():
    assets=read(EDITION/'edition.json')
    evidence=read('preflight/A-1-context.json')
    for name,row in assets.items():
        p=EDITION/(name+'.webp')
        assert sha(p)==sha(R/'dist'/p.relative_to(R/'public'))==row['sha256']
        src=F/'preflight/wide.png' if name=='entrance' else R/'public/assets/hearth'/(
            'phase2b3e' if name in ['merino','salon'] else 'phase2b3d1')/'v1'/(name+'.webp')
        assert row['source']==sha(src)
    assert evidence['state']=='fireside'
    assert evidence['productionHash'].startswith('7aa18bc729a')
    catalog=read(R/'scripts/handoff/approved.json')['assets']
    master='blender/authored/phase2b3e/Winter-Cafe-2B3E-r2.blend'
    assert sha(R/master)==catalog[master]
    return dict(files=assets,master=master,approved=catalog[master],priorIndex=evidence['productionHash'],
                index=sha(R/'dist/index.html'),edition=sha(EDITION/'edition.json'))

def timing(row):
    b=row['benchmark']
    end=row['end']
    info=row['info']
    assert not row['headless'] and row['backgroundDesktop'] and row['powerSupply']=='Online'
    assert not b['uncapped'] and b['elapsedMs']>=row['duration']
    assert row['collisions']==0 and abs(info['dpr']-1)<1e-6 and info['visibility']=='visible'
    assert b['gpuMs'] and info['runtime']['stage']=='ready'
    assert b['pose']['id']=='D' if row['mode']=='D' else row['turns']>=row['duration']//5500
    frames=b['frameMs']
    return dict(variant=row['variant'],mode=row['mode'],round=row['round'],preset=b['quality'],
        target=(b['seatedRate'] or 60) if row['mode']=='D' else 60,
        warmup=b['warmup'],seconds=b['elapsedMs']/1000,fps=b['fps'],count=frames['samples'],
        median=frames['median'],p95=frames['p95'],p99=frames['p99'],worst=frames['max'],
        over20=b['gaps']['over20ms'],over33=b['gaps']['over33_3ms'],
        over80=sum(g['ms']>80 for g in b['gaps']['events']),cpu=b['cpuMs']['median'],gpu=b['gpuMs']['median'],
        gpuMsPerSecond=row['gpuMsPerSecond'],mainDutyPct=main_duty(row),
        heapEnd=end['heap'],resources=end['resources'],body=info['bodyBytes'],resident=info['inventory']['bytes'],
        textures=b['textures'],geometry=b['geometries'],draws=b['drawCalls'],triangles=b['triangles'],
        callsMean=row['calls']['mean'],trianglesMean=row['triangles']['mean'],
        viewport=[row['size']['width'],row['size']['height']],start=info['buffer'],buffer=[b['width'],b['height']],
        changes=end['runtime']['changes'],turns=row['turns'],longTasks=row['longTasks'],
        gaps=[event for event in b['gaps']['events'] if event['ms']>55],
        gpuSamples=b['gpuMs'],cpuSamples=b['cpuMs'])

def pool(rows):
    groups={}
    for key in sorted({r['variant']+'-'+r['mode'] for r in rows}):
        subset=[r for r in rows if r['variant']+'-'+r['mode']==key]
        def values(k):return [r[k] for r in subset]
        total=sum(values('count'))
        out={k:med(values(k)) for k in ('median','p95','p99','cpu','gpu','mainDutyPct','gpuMsPerSecond',
            'heapEnd','resources','body','resident','textures','geometry','draws','triangles','callsMean','trianglesMean')}
        out.update({k:sum(values(k)) for k in ('over20','over33','over80','count','seconds')})
        out.update(n=len(subset),fps=total/out['seconds'],worst=max(values('worst')),
            worstP99=max(values('p99')),target=subset[0]['target'],
            changes=sum(map(len,values('changes'))),buffers=sorted(set('%d × %d'%tuple(b) for b in values('buffer'))),
            gpuBounds=[min(values('gpu')),max(values('gpu'))],rateBounds=[min(values('fps')),max(values('fps'))])
        groups[key]=out
    return groups

def start(row):
    marks=row['marks']
    nav=row['nav']
    operations=row['operations']
    data=row['resources']
    assert row['paint'] and row['state'] in ['fireside','progressive']
    def stage(k):
        return marks.get('cafe:'+k)
    def span(k,end):
        if stage(end) is not None and stage(k) is not None:
            return stage(end)-stage(k)
    finish=stage('complete')
    assert finish and row['end']>=finish
    if row['v']=='B':
        assert row['profile']['stage']=='ready' and stage('interactive')<finish
        assert all(o=='ktx2' for o in row['profile']['finishes'].values())
    return dict(v=row['v'],i=row['i'],scenario=row['scenario'],speed=row['speed'],latency=row['latency'],
        launchMs=row['launchMs'],navigation=0,html=nav['responseStart'],fcp=dict(row['paint'])['first-contentful-paint'],
        shell=marks['welcome'],poster=stage('poster'),module=stage('module'),
        initialJsEnd=max(r['end'] for r in data if r['path'].endswith('.js') and r['begin']<stage('module')),
        renderer=span('renderer','rendererReady'),context=operations['getContext']['ms'],
        architecture=span('architecture','architectureReady'),reflection=span('environmentStart','environmentEnd'),
        linked=operations['linkProgram']['count'],statusMs=operations['getProgramInfoLog']['ms'],
        parallel=row['parallel'],programs=span('shaders','shadersReady'),
        firstSubmit=span('firstSubmit','firstDraw'),nearby=stage('nearby'),basis=span('basis','basisReady'),
        first=stage('firstDraw'),available=stage('interactive') or stage('firstDraw'),
        # The 3E control renders a partial room while the study is pending.
        entry=stage('interactive') or finish,finish=finish,confirmed=row['end'],resources=stage('resources'),
        essential=row['essential'],body=row['total'],transfer=row['received'],deferred=row['total']-row['essential'],
        uploadCalls=sum(v['ms'] for k,v in operations.items() if k in ['texSubImage2D','compressedTexSubImage2D','bufferData']),
        longTasks=row['long'],marks=marks,operations=operations,files=data,slowCalls=row['calls'])

def startups(build):
    trials=[]
    groups={}
    for path in sorted((F/'boot').glob('*.json')):
        data=read(path)
        assert data['productionHash']==build
        trials.append(start(data))
    for mode in 'AB':
        for profile in ('fresh','context','cold','warm','50','10'):
            block=[r for r in trials if r['v']==mode and r['scenario']==profile]
            assert len(block)==3
            group={}
            for k in block[0]:
                values=[r[k] for r in block if type(r[k]) in (int,float)]
                if values:
                    group[k]=med(values)
                    if k in ('entry','finish','fcp','first','poster','available'):
                        group[k+'Range']=[min(values),max(values)]
            groups[mode+'-'+profile]=group
    return dict(groups=groups,trials=trials)

def visual():
    def diff(a,b):
        with Image.open(F/a) as ia, Image.open(F/b) as ib:
            a=ia.convert('RGB')
            b=ib.convert('RGB')
            if b.size!=a.size:
                b=b.resize(a.size,Image.Resampling.LANCZOS)
            delta=ImageChops.difference(a,b)
            return dict(mean=s.mean(ImageStat.Stat(delta).mean),
                over8pct=100*sum(delta.convert('L').histogram()[9:])/(a.width*a.height))
    vis={}
    base=read('visual/A-capture.json')
    for key in 'ABCLHUDE':
        record=read('visual/'+key+'-capture.json')
        assert record['colliders']==base['colliders']
        assert record['info']['inventory']['bytes']==base['info']['inventory']['bytes']
        views={}
        for view in ['A','D','F','Walk','Table','Cloth','Detail']:
            row=record['views'][view]
            filename=f'visual/{key}-{view}.png'
            assert row['sha256']==sha(F/filename)
            for k in ('worldMatrix','projectionMatrix'):
                assert row['camera'][k]==base['views'][view]['camera'][k],(key,view,k)
            views[view]=dict(path=filename,sha256=row['sha256'],**diff('visual/A-'+view+'.png',filename))
        vis[key]=dict(views=views,initial=record['info']['buffer'],programs=record['info']['runtime']['programs'],
                      textures=record['info']['inventory']['bytes'])
    return dict(modes=vis,entryDiff=diff('sequence/first.png','sequence/final.png'),
        sequence=read('sequence/sequence.json')['frames'],sizes=read('sequence/screens.json'),
        supports=read('visual/supports.json'))
def trace(path='trace/B-Walk-2.json'):
    test=read(path)
    t=test['trace']
    return dict(calibrated=t['calibrated'],lost=t['lost'],driftMs=t['driftMs'],
        events=t['received'],gaps=t['gaps'],probe=t['probe'],timing=timing(test))

def cost(mode):
    samples=read(f'cost-{mode}/cost.json')['samples']
    result=[]
    for i in range(1,len(samples)-1,2):
        prev,sample,post=samples[i-1:i+2]
        assert prev['condition']==post['condition']=='control' and sample['changes']>0
        gpu,control=sample['gpu']['median'],(prev['gpu']['median']+post['gpu']['median'])/2
        cpu,prior=sample['cpu']['median'],(prev['cpu']['median']+post['cpu']['median'])/2
        result.append(dict(condition=sample['condition'],gpu=gpu,control=control,delta=control-gpu,
                           cpu=cpu,cpuDelta=prior-cpu,range=[prev['gpu']['median'],post['gpu']['median']],
                           calls=sample['calls'],triangles=sample['triangles'],seconds=sample['ms']/1000))
    return result

def cycle():
    e=read('endurance/soak.json')
    points=e['points']
    assert len(points)==30
    live=read('repeat/lifecycle.json')
    hidden=read('native/hidden.json')
    assert hidden['changes'][0][0]=='hidden' and hidden['resumed']['stats']['active']
    assert all(d['draws']==0 for d in hidden['samples']+live['samples'])
    assert all(r['identical'] for r in live['cycles'])
    return dict(minutes=len(points),wallSeconds=(points[-1]['at']-e['info']['readyDraw'])/1000,
        points=points,range={k:[min(p[k] for p in points),max(p[k] for p in points)] for k in
        ('textures','geometries','calls','requests','usedSize','nodes','jsEventListeners','fps','gpu','p99','max')},
        background=live['samples']+hidden['samples'],changes=hidden['changes'],cycles=live['cycles'])

def followup():
    # Extra launcher checks and a separate traced route. Never pool with principal trials.
    output={}
    for key in ['initial','verified']:
        rows=[]
        for path in sorted((F/'launcher'/key/'smoke').glob('*-*-*.json')):
            item=read(path)
            assert item['productionHash']==read('build.json')['index.html']
            if key=='verified':
                assert item['cpu']==read('boot/B-1-fresh.json')['cpu'] and 'mainThread' in item
            rows.append(dict(timing(item),sha256=sha(path),path=path.relative_to(R).as_posix()))
        assert len(rows)==8
        output[key]=rows
    output['verifiedLauncher']='artifacts/phase2b3f/launcher/verified/qualification.json'
    output['schemaTests']=3
    output['traceAuto']=trace('trace-auto/C-Walk-2.json')
    first='trace-auto/C-Walk-1.json'
    for path in [first,'trace-auto/C-Walk-2.json']:
        assert read(path)['productionHash']==read('build.json')['index.html']
    output['precedingWalk']=timing(read(first))
    return output


def assemble():
    art=release()
    series={}
    for tag,n in [('primary',24),('720',16),('1080',16),('1440',6)]:
        rows=[]
        for path in sorted((F/tag).glob('*-*-*.json')):
            row=read(path)
            assert row['productionHash']==art['index']
            rows.append(dict(timing(row),path=path.relative_to(R).as_posix(),sha256=sha(path)))
        assert len(rows)==n,(tag,len(rows))
        series[tag]=dict(trials=rows,groups=pool(rows))
    power=read('power.json')
    assert len(power['conditions'])==24 and {v['power'] for v in power['conditions'].values()}=={'Online'}
    device=read('primary/B-D-1.json')
    machine={k:device[k] for k in ('commit','system','logicalCores','ram','browser','sourceDirty','backgroundDesktop','headless','power','powerSupply')}
    machine.update(cpu=processor(F,device),gpu=device['info']['gpu'],screen=read('display.json'),
        api=device['info']['hardware']['api'],extensions=device['info']['inventory']['extensions'])
    preflight=[]
    for path in sorted((F/'prior').glob('*.json')):
        item=read(path)
        preflight.append(dict(scenario=item['scenario'],variant=item['v'],iteration=item['i'],
            programCount=item['operations']['linkProgram']['count'],end=item['end'],first=item['marks']['first'],
            infoMs=item['operations']['getProgramInfoLog']['ms']))
    return dict(schema=1,phase='2B.3F',measurementDate='2026-12-31 Pacific',machine=machine,
        metadata=dict(runs='Hardware Chromium on a private desktop, D3D11, AC, live effects and a 60 Hz application cap. Trial warm-up is three seconds at target cadence.',
          estimates='Resident bytes estimate unique scene image allocations including mipmaps. GPU ms/s = mean query ms × submissions/s. Main duty is CDP TaskDuration divided by elapsed wall time. No watts or battery readings.',
          units='ms, encoded response bodies in bytes, viewport in CSS pixels, buffer in device pixels. HTTP transfer includes Chromium timing overhead. Navigation time starts at document navigation.',
          aggregation='FPS is pooled over delivered intervals. Other main rows are medians of per-run values. Tail counts are sums. Slow cadence trips 33.3 ms naturally.',
          labels={'A':'3E live','B':'Progressive Balanced','C':'Automatic','D':'Balanced seat 30','E':'Balanced seat 24','H':'High','U':'Ultra','L':'Low'},
          preflight='Preliminary prior-build probes may sample before final submission. Compare ready programs and use the post-draw boot series for decisions.',
          electricalPower=None,secondComputer='pending'),
        art=art,series=series,preflight=preflight,boot=startups(art['index']),power=power,
        trace=trace(),cost={m:cost(m) for m in 'AB'},efficiency=cycle(),visual=visual(),
        followup=followup(),verification=read('verification.json'),recommendation='CONDITIONALLY APPROVE')

if __name__=='__main__':
    report=assemble()
    output=Path(sys.argv[1]) if len(sys.argv)>1 else TARGET
    with output.open('x',encoding='utf8') as dest:
        json.dump(report,dest,ensure_ascii=False,allow_nan=False,indent=2)
        dest.write('\n')
    print(output,sha(output))
