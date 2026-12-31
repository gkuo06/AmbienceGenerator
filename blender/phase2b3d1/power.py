"""Map UTC benchmark windows to explicit Windows AC and standby transition records.
Only examine kernel power event IDs in the requested run window. No settings changes.
"""
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path


def events(start,end):
    cmd="""$from = [datetimeoffset]::Parse('%s').LocalDateTime
$until = [datetimeoffset]::Parse('%s').LocalDateTime
try {
$rows = Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-Kernel-Power';Id=105,506,507,42,107;StartTime=$from;EndTime=$until} -ErrorAction Stop
} catch {
    if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound,*') { exit 0 }
    throw
}
foreach ($r in $rows) {
  $ac=(([xml]$r.ToXml()).Event.EventData.Data | Where-Object { $_.Name -eq 'AcOnline' }).'#text'
  Write-Output "$($r.TimeCreated.ToUniversalTime().ToString('o')),$($r.Id),$ac"
}"""%(start.isoformat(),end.isoformat())
    out=subprocess.run(['powershell.exe','-NoProfile','-Command',cmd],capture_output=True,text=True,check=True)
    return sorted([line.split(',') for line in out.stdout.splitlines() if line.strip()])


def parse(value):
    return dt.datetime.fromisoformat(value.replace('Z','+00:00'))


def history(folder,log):
    windows=[]
    payload=log.read_bytes()
    for line in payload.decode('utf16' if payload.startswith(bytes([255,254])) else 'utf-8-sig',errors='replace').splitlines():
        if not line.startswith('Timing '):
            continue
        _,code,num,mode,stamp=line.split()
        name=f'{code}-{mode}-{num}'
        file=folder/(name+'.json')
        if not file.exists():
            continue
        record=json.loads(file.read_text(encoding='utf8'))
        start=parse(stamp)
        elapsed=record['end']['now']-record['benchmark']['gaps']['firstTimestamp']+3200
        last=start+dt.timedelta(milliseconds=elapsed)
        windows.append((name,start,last,record))
    s=parse(windows[0][-1]['createdUTC'])
    changes=events(s,dt.datetime.now(dt.timezone.utc))
    initial=windows[0][-1]['powerSupply']
    result=dict(processStart=initial,transitions=changes,conditions={})
    for name,start,last,record in windows:
        state=initial
        sleep=False
        during=[]
        for utc,code,ac in changes:
            when=parse(utc)
            if when<start:
                if code=='105':
                    state='Online' if ac.lower()=='true' else 'Offline'
                if code in ('506','42','507','107'):
                    sleep=code in ('506','42')
            elif when<=last:
                during.append(code)
        supply='Interrupted' if sleep or during else state
        result['conditions'][name]=dict(power=supply,events=during,timingUTC=start.isoformat(),approxEndUTC=last.isoformat())
    return result


if __name__=='__main__':
    folder,log,destination=map(Path,sys.argv[1:])
    report=history(folder,log)
    with destination.open('x',encoding='utf8') as f:
        json.dump(report,f,indent=2)
        f.write('\n')
    print(report['transitions'])
