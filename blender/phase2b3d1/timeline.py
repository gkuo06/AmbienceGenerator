"""Correlate browser GPU capability discovery with animation delivery, even during warmup."""
from datetime import datetime
import gzip
import json
from pathlib import Path


def discovery(file,record):
    trace=record['trace']
    probe=trace['probe']
    if trace['lost'] or not trace['calibrated']:
        raise ValueError(f'Incomplete calibration or missing events in {file}')
    origin=trace['anchor']/1000-trace['start']
    epoch=probe['epoch']
    start=datetime.fromisoformat(record['createdUTC']).timestamp()*1000
    first=record['benchmark']['gaps']['firstTimestamp']
    reports=[]
    with gzip.open(file.with_suffix('.ndjson.gz'),'rt',encoding='utf8') as stream:
        for row in stream:
            if 'CollectDawnInfo' not in row:
                continue
            ts,duration,pid,tid,name,phase=json.loads(row)
            if phase!='X' or duration<=0:
                continue
            when=ts/1000-origin
            duration/=1000
            late=[c for c in probe['delays'] if c['start']<when+duration and c['now']>when]
            reports.append(dict(event=name,thread=trace['threads'][f'{pid}/{tid}'],
                durationMs=duration,pageTimeMs=when,secondsFromBrowserMetadata=(epoch+when-start)/1000,
                relativeToSteadyMs=when-first,overlapsWarmup=when<first,
                callbackGapsMs=[c['t']-c['start'] for c in late],
                matchedIntervalsMs=[g['ms'] for g in trace['gaps']
                    if g['timestamp']-g['ms']<when+duration and g['timestamp']>when]))
    return reports


def report(folder):
    markers=[]
    for f in [*sorted((folder/'trace').glob('*.json')),folder/'still-trace/A-D-2.json']:
        r=json.loads(f.read_text(encoding='utf8'))
        events=discovery(f,r)
        markers.append(dict(file=f.relative_to(folder).as_posix(),events=events,
            observedAPICalls=r['trace']['probe']['api'],resources=r['trace']['probe']['newResources'],
            pageTraceClockDriftMs=r['trace']['driftMs'],lost=r['trace']['lost']))
    return markers


if __name__=='__main__':
    import sys
    base=Path(sys.argv[1])
    result=report(base)
    with (base/'timing-evidence.json').open('x',encoding='utf8') as fp:
        json.dump(result,fp,indent=2)
        fp.write('\n')
    for item in result:
        print(item['file'],item['events'])
