"""Estimate the protected-file increment independently of exchange history. Never publishes."""
from pathlib import Path
import json,sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts/handoff'))
import assets, exchange
from core import Settings,git,git_state,load
from cli import scan,verify_workspace

def compare(revision):
    cfg=Settings()
    state=git_state(ROOT)
    physical=scan(cfg)
    verify_workspace(cfg,physical)
    old=json.loads(git(ROOT,'show',revision+':scripts/handoff/approved.json'))['assets']
    pins,label=assets.protected(ROOT)
    before={p:physical[p] for p,h in old.items() if physical.get(p,{}).get('sha256')==h}
    assert len(before)==len(old),'An earlier pin is missing or changed'
    now={p:physical[p] for p in pins}
    changes=assets.delta(before,now)
    baseline=exchange.unique(before)
    pending={k:n for k,(p,n) in exchange.unique(now).items() if k not in baseline}
    edition=load(ROOT/'artifacts/phase2b3c/asset-manifest.v1.json')
    for item in [edition['master'],*edition['inputs']]:
        actual=now[item['file']]
        assert actual['classification']=='required' and actual['bytes']==item['bytes'] and actual['sha256']==item['sha256']
    base,_=exchange.accepted(cfg,state)
    head=exchange.discover(cfg,state,base) if cfg.config.exists() else None
    objects=exchange.inspect_objects(cfg,physical) if cfg.config.exists() else {}
    return dict(milestone=label,gitHead=state['commit'],branch=state['branch'],
                tracking=state['upstream'],dirty=bool(state['dirty']),accepted=base and base['id'],
                latestVisible=head and head['id'],exchangeInitialized=cfg.config.exists(),
                localFiles=len(physical),localUniqueObjects=len(exchange.unique(physical)),
                missingObjectBytes=objects.get('missingBytes'),unreadableObjects=objects.get('placeholders'),
                protectedBefore=len(old),protectedAfter=len(pins),relativeTo=revision,
                changes=changes,newObjects=len(pending),incrementalBytes=sum(pending.values()),
                interpretation='A local comparison of protected assets against a Git catalog. '
                'It does not establish a shared baseline, a clean source revision or cloud delivery.')

if __name__=='__main__':
    report=compare(sys.argv[1])
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open('x',encoding='utf8') as f:
            json.dump(report,f,indent=2)
            f.write('\n')
    print(json.dumps(report,indent=2))
