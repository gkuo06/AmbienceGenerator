import {spawnSync} from 'node:child_process';
const jobs=[
  ['D',1440,900,256],['D',1920,1080,256],['Detail',1600,1200,256],['A',1440,900,192],['D',2560,1080,128],
];
for(const [view,width,height,samples] of jobs){
  const child=spawnSync(process.execPath,['blender/phase2b2/run.mjs','render','--view',view,
    '--width',String(width),'--height',String(height),'--samples',String(samples),'--final',
    '--name',`cycles-${view}-${width}x${height}`],{stdio:'inherit',windowsHide:true});
  if(child.status!==0)throw new Error('Final render failed: '+view+' '+width);
}
