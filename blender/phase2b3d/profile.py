"""Summarize supplemental material-cost trials and classify long-frame evidence conservatively."""
import json
from statistics import median
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]/'artifacts/phase2b3d'


def read(p):
    return json.loads(p.read_text())


def run():
    r = {}
    for k in 'GB':
        data = [read(BASE/'materials'/f'{k}-D-{i}.json') for i in (1,2,3)]
        for entry in data:
            assert entry['mode']=='D' and entry['backgroundDesktop'] and not entry['headless']
            assert entry['benchmark']['elapsedMs']>=15000 and entry['benchmark']['quality']=='balanced'
            assert entry['triangles']['max']==261160
        times = [d['benchmark']['gpuMs']['median'] for d in data]
        r[k] = dict(medians=times,median=median(times),triangles=261160,
                    calls=[d['benchmark']['drawCalls'] for d in data])
    r['delta'] = r['B']['median']-r['G']['median']
    r['note'] = ('Matched loaded B placement and rig. G disables texture reads on the test material before warmup. '
                 'Time includes the full frame. The difference is an estimate, not an isolated draw timer.')
    r['gaps'] = {}
    for name,folder in [('A','original'),('B','study'),('C','study')]:
        for view in ['D','Walk']:
            trials = [read(BASE/folder/f'{name}-{view}-{i}.json') for i in (1,2,3)]
            events = [evt for d in trials for evt in d['benchmark']['gaps']['events']]
            r['gaps'][name+'-'+view] = dict(events=len(events),
                precedingSubmissionOver20=sum((e['previousCpuMs'] or 0)>20 for e in events),
                tasks=sum(len(d['longTasks']) for d in trials),
                p99=[round(d['benchmark']['frameMs']['p99'],2) for d in trials],
                max=[round(d['benchmark']['frameMs']['max'],2) for d in trials])
    with (BASE/'material-probe.json').open('x') as f:
        f.write(json.dumps(r,indent=2)+'\n')
    print(r)


if __name__=='__main__':
    run()
