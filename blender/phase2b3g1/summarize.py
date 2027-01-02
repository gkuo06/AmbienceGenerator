"""Build the concise review JSON from external evidence. Never rewrite a campaign."""
import sys, struct
from pathlib import Path
from hashlib import sha256
from collections import Counter
from results import machine, read, write
from benchmark import release

ROOT=Path(__file__).resolve().parents[2]
TITLE='Winter-Cafe-Technical-Audit-Phase-2B.3G.1'
VIEWS=['D','Walk','Pastry','Wide','F']

def sha(path):
    return sha256(path.read_bytes()).hexdigest()

def resources(root):
    stats={}
    for label,path in [('preEdit','before/B'),('B','release/B'),('W','release/W')]:
        d=read(root/(path+'-capture.json'))['info']
        inv=d['inventory']
        requests=d['resources']
        west={r['name']:r['bytes'] for r in requests if r['name'].startswith('/assets/west')}
        deferred=sum(r['bytes'] for r in requests if r['name'].endswith('.ktx2') or '/basis_transcoder-' in r['name'])
        assert len(requests)==len(set(r['name'] for r in requests))
        assert len(west)==(6 if label=='W' else 0)
        stats[label]=dict(encodedBody=d['bodyBytes'],wireEstimate=d['transferBytes'],essential=d['bodyBytes']-deferred,
                          deferred=deferred,textureEstimate=inv['bytes'],requests=len(requests),glStorage=len(inv['gpuUploads']))
    stats['added']={k:v-stats['B'][k] for k,v in stats['W'].items()}
    stats['requests']=west
    stats['maps']=[r for r in inv['maps'] if r['name'].startswith('West /')]
    assert len(stats['maps'])==2 and all(m['format']=='BC7' for m in stats['maps'])
    assert sum(m['bytes'] for m in stats['maps'])==stats['added']['textureEstimate']
    assert sum(west.values())==stats['added']['encodedBody']
    old=read(root/'release/B-capture.json')['info']['inventory']
    unique=lambda inv:Counter(tuple(r) for r in inv['gpuUploads'])
    diff=unique(inv)-unique(old)
    assert unique(old)-unique(inv)=={} and diff.total()==4
    stats['additionalStorage']=[list(r) for r in diff.elements()]
    stats['meaning']='Encoded HTTP body. Deferred includes Basis and all KTX2 maps. Wire includes browser-estimated protocol overhead. Residency estimates count mip levels, not driver overhead.'
    return stats

def compare(root):
    photos={}
    for suffix,views in [('',10),('1080',3)]:
        modes=[('before','H'),('release','J')] if suffix else [('before','B'),('release','W')]
        records=[read(root/(d+suffix)/(k+'-capture.json'))['views'] for d,k in modes]
        assert len(records[0])==len(records[1])==views
        for view,a in records[0].items():
            b=records[1][view]
            for key in ('worldMatrix','projectionMatrix','resolution'):
                assert a['camera'][key]==b['camera'][key]
            base=root/('before'+suffix)/(modes[0][1]+'-'+view+'.png')
            west=root/('release'+suffix)/(modes[1][1]+'-'+view+'.png')
            cycles=root/('cycles'+suffix)/(view+'.png')
            assert sha(base)==a['sha256'] and sha(west)==b['sha256']
            for file in [base,west,cycles]:
                with file.open('rb') as stream:
                    assert struct.unpack('>II',stream.read(24)[16:])==((1920,1080) if suffix else (1440,900))
            if not suffix:
                assert sha(root/'release'/base.name)==sha(base)
                if view=='D':assert sha(west)==sha(base)
            photos[view+suffix]=[sha(base),sha(west),sha(cycles)]
    return dict(order=['preEdit','west','approved3C'],identicalProgressive=10,unchangedFireside=True,
                matchedViews=10,matchedHD=3,sha256=photos)

def budgets(g,res):
    def uplift(field):
        return max(round(g['W-'+v][field]-g['B-'+v][field],4) for v in VIEWS)
    def test(value,limit,strict=False):
        return dict(measured=value,limit=limit,comparison='<' if strict else '<=',
                    **{'pass':value<limit if strict else value<=limit})
    add=res['added']
    return dict(cameraDelta=test(round(g['W-D']['gpu']-g['B-D']['gpu'],4),.75),
                delta=test(uplift('gpu'),.75),gpu=test(g['W-D']['gpu'],14),gpu95=test(g['W-D']['gpu95'],15.5,True),
                p99=test(max(g['W-'+v]['p99'] for v in VIEWS),18),
                everyP99=test(max(max(g['W-'+v]['p99Series']) for v in VIEWS),18),
                calls=test(uplift('calls'),8),triangles=test(uplift('triangles'),25000),
                texture=test(add['textureEstimate'],6*1048576),essential=test(add['essential'],.2*1048576),
                deferred=test(add['deferred'],1.25*1048576),extraPasses=test(0,0))

def main(root):
    report=machine(root)
    assert not read(root/'power.json')['events']
    assert len(report['groups'])==10 and all(r['runs']==3 for r in report['groups'].values())
    assert len(report['diagnostics'])==12 and len(report['startup'])==6 and len(report['widescreen'])==6
    assert all(v['runs']==3 for v in report['startup'].values())
    files=release(root/'dist-release')
    assert files==release(root/'dist-recheck')==read(root/'build.json')
    assert files['index.html']==report['productionHash']
    assert all(x['productionHash']==report['productionHash'] for x in map(read,(root/'boot').glob('*.json')))
    report['release']=dict(files=files,verifiedRebuild=True,edition=files['assets/west/v1/edition.json'])
    core=[r for r in report['trials'] if r['tag']=='trials']
    records=report.pop('trials')
    write(root/'qualification.json',dict(**report,trials=records))
    report['method']='Three 60 s windows per condition. Median of per-trial statistics, total event counts. Draws and triangles sample every 15th draw. Untraced, foreground, private Windows desktop, AC, 1440x900, Balanced, DPR 1, 60 Hz app limit. Times in ms. Browser launch excluded from readiness.'
    report['keys']={'B':'3F Progressive','W':'West','K':'Joinery only','P':'No food or serving batch','G':'No glass',
                    'S':'Without local accents and contacts','T':'Compact','V':'WebP','H':'Progressive High','J':'High','Y':'Automatic'}
    report['worst']={v:max([r for r in core if r['variant']==v],key=lambda r:r['worst']) for v in ['B','W']}
    report['resources']=resources(root)
    report['comparison']=compare(root)
    src=read(ROOT/'blender/authored/phase2b3g1/r2/selection.json')
    assembly=read(root/'release/W-capture.json')['info']['hearth']['west']
    total=sum(assembly['triangles'].values())
    report['geometry']=dict(placed=src['placed'],runtime=total,removedInstances=assembly['removed'],
                            reductionPct=round(100*(1-total/src['placed']),3),batches=assembly['triangles'])
    support=read(root/'release/support-report.json')
    assert all(r['status']=='pass' for r in support['checks'])
    support['checks']=len(support['checks'])
    report['placement']=support
    report['checks']=budgets(report['groups'],report['resources'])
    report['acceptance']='Largest matched difference between group medians. Signed changes. Frame interval p99 is also checked in every individual west run. Zero additional scene passes by design review.'
    report.update(read(root/'review.json'))
    report['preservation'].update(working=src['sha256'],source=src['source'],selection=sha(ROOT/'blender/authored/phase2b3g1/r2/selection.json'))
    report['evidence']={'index':'INDEX.md','hashes':'SHA256SUMS','viewer':'Compare.html','campaign':root.name,
                        'qualificationSHA256':sha(root/'qualification.json')}
    write(root/(TITLE+'.json'),report)

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
