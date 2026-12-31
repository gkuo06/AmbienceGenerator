"""Retain every trial. Replace only those with externally recorded AC or sleep changes."""
import csv
import json
import sys
from pathlib import Path
from itertools import product
from summarize import read,run,values,ORDER,POSES
from power import history

ROOT=Path(__file__).resolve().parents[2]
E=ROOT/'artifacts/phase2b3d1'


def resolve():
    records=[]
    conditions={}
    unused=[]
    for folder in ('primary','repeat'):
        cond=read(E/f'{folder}-power.json')
        conditions[folder]=cond
        for name,observed in cond['conditions'].items():
            item=read(E/folder/(name+'.json'))
            item['file']=folder+'/'+name+'.json'
            if observed['power']=='Online':
                records.append(item)
            else:
                unused.append(dict(source=item['file'],condition=observed,values=values(item),gaps=item['benchmark']['gaps']['events']))
    for mode,view in product(ORDER,POSES):
        assert len([r for r in records if r['mode']==view and r['variant']==mode])==3,(mode,view)
    summary=run(E/'primary',records=records)
    summary.update(power=conditions,excluded=unused,
        selection='All trials fully on line power and outside standby. Repeats were scheduled only by power records, independently of frame times.')
    return summary


if __name__=='__main__':
    s=resolve()
    with (E/'matched.json').open('x',encoding='utf8') as f:
        json.dump(s,f,indent=2)
        f.write('\n')
    with (E/'primary/trials.csv').open('x',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=s['trials'][0])
        writer.writeheader()
        writer.writerows(s['trials'])
    for k,r in s['groups'].items():
        print(k,*[round(r[f],3) if r[f]!=None else None for f in ['fps','p95','p99','worst','over20','over33','cpu','gpu','ready']])
