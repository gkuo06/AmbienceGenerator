"""Read-only power, panel and GPU records for captured UTC timing windows."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode=True
from benchmark import display
from power import history

target,log=map(Path,sys.argv[1:])
result=history(target/'primary',log)
for file,obj in [('power.json',result),('display.json',display())]:
    with (target/file).open('x') as f:
        json.dump(obj,f,indent=2)
        f.write('\n')
with (target/'primary-timing.txt').open('x') as f:
    for row in log.read_text(encoding='utf16' if log.read_bytes().startswith(b'\xff\xfe') else 'utf8').splitlines():
        if row.startswith(('Timing ','Result ')):print(row,file=f)
print('Trials',len(result['conditions']),'power',set(e['power'] for e in result['conditions'].values()),result['transitions'])
