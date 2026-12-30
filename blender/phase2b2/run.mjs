import { spawnSync } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
const root=process.cwd(), action=process.argv[2];
const supported=['author','render','bake','export','verify'];
if(!supported.includes(action))throw new Error('Use '+supported.join(', '));
const binary=process.env.BLENDER_PATH||'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe';
const logDir=path.join(root,'artifacts/phase2b2/logs');fs.mkdirSync(logDir,{recursive:true});
const log=fs.openSync(path.join(logDir,action+'-'+Date.now()+'.log'),'w');
console.log('Blender',action,process.argv.slice(3).join(' '));
const child=spawnSync(binary,['--background','--factory-startup','--python-exit-code','1','--python',
  path.join(root,'blender/phase2b2',action+'.py'),'--',...process.argv.slice(3)],{
    cwd:root,stdio:['ignore',log,log],windowsHide:true,
    env:{...process.env,BLENDER_USER_CONFIG:path.join(root,'blender/authored/phase2b2/config'),
      BLENDER_USER_EXTENSIONS:path.join(root,'blender/authored/phase2b2/extensions')},
});
fs.closeSync(log);
if(child.error)throw child.error;
console.log('Blender',action,'exit',child.status);
if(action==='export' && child.status===0){
  const optimize=spawnSync(process.execPath,['blender/phase2b2/optimize.mjs'],{cwd:root,stdio:'inherit',windowsHide:true});
  if(optimize.error)throw optimize.error;
  if(optimize.status)throw new Error('Runtime export validation or optimization failed');
}
process.exitCode=child.status||0;
