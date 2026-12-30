import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
const root = process.cwd(), dir = path.join(root, 'artifacts/phase2b2/devices');
fs.mkdirSync(dir, {recursive:true});
const development=path.join(root,'blender/authored/phase2b2');fs.mkdirSync(development,{recursive:true});
const binary = process.env.BLENDER_PATH || 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe';
const reports = [];
for (const device of ['ONEAPI','CPU','CUDA','OPTIX']) {
  const file = path.join(dir,device+'.json');
  if (!fs.existsSync(file)) {
    const log = fs.openSync(path.join(dir,device+'.log'),'w');
    const run = spawnSync(binary,['--background','--factory-startup','--python-exit-code','1','--python',path.join(root,'blender/phase2b2/devices.py'),'--','--device',device], {
      cwd:development, stdio:['ignore',log,log], windowsHide:true,
      env:{...process.env, BLENDER_USER_CONFIG:path.join(root,'blender/authored/phase2b2/config')},
    });
    fs.closeSync(log);
    if (!fs.existsSync(file)) fs.writeFileSync(file,JSON.stringify({device,passed:false,exitCode:run.status,error:String(run.error||'Render process failed; inspect log')},null,2));
  }
  const record = JSON.parse(fs.readFileSync(file,'utf8'));
  reports.push(record);
  console.log(device, record.passed ? record.renders.map(r=>r.seconds.toFixed(3)).join(' / ')+' seconds cold / warm' : record.error);
}
const supported = reports.filter(r=>r.passed && r.device !== 'CPU').sort((a,b)=>a.renders[1].seconds-b.renders[1].seconds);
const chosen = supported[0] || reports.find(r=>r.passed);
if (!chosen) throw new Error('No Cycles device completed the reference render');
fs.writeFileSync(path.join(dir,'selected.json'),JSON.stringify({device:chosen.device,basis:'Fastest successful GPU warm render, otherwise CPU; fixed original Camera D 480x300 / 16 samples.',reports},null,2)+'\n');
console.log('Selected', chosen.device);
