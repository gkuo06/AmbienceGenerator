// Supplementary investigation, kept separate from the six unprofiled minute runs.
import {chromium} from '@playwright/test';
import fs from 'node:fs';
const dir='artifacts/phase2b2/performance/diagnostics';fs.mkdirSync(dir,{recursive:true});
const browser=await chromium.launch({headless:true,channel:'chromium',args:['--use-angle=d3d11']});
try{
 for(const shadow of [true,false]){
  const context=await browser.newContext({viewport:{width:1440,height:900},deviceScaleFactor:1,reducedMotion:'no-preference'});
  const page=await context.newPage();
  await page.goto('http://127.0.0.1:4173/?test=1');await page.evaluate(()=>window.__cafe.assetsReady());
  await page.locator('#explore').click();await page.evaluate(()=>window.__world.walkRoute([[0,0,-2.35]]));await page.keyboard.press('KeyE');
  await page.waitForFunction(()=>window.__cafe.stats().seat==='D'&&getComputedStyle(document.querySelector('#fade')).opacity==='0');
  await page.evaluate(enabled=>window.__world.scene.traverse(object=>{
    if(object.isPointLight&&Math.abs(object.position.z+5.60)<.001)object.castShadow=enabled;
  }),shadow);
  const cdp=await context.newCDPSession(page);
  await cdp.send('Profiler.enable');await cdp.send('Profiler.setSamplingInterval',{interval:10000});await cdp.send('Profiler.start');
  const data=await page.evaluate(async()=>{
    const longTasks=[];const observer=new PerformanceObserver(list=>longTasks.push(...list.getEntries().map(e=>({start:e.startTime,duration:e.duration}))));
    observer.observe({type:'longtask'});
    try{return {benchmark:await window.__cafe.benchmark({durationMs:30000,warmup:180,uncapped:false}),longTasks};}
    finally{observer.disconnect();}
  });
  const {profile}=await cdp.send('Profiler.stop');
  const counts=new Map();for(const id of profile.samples??[])counts.set(id,(counts.get(id)??0)+1);
  const hotspots=profile.nodes.map(n=>({function:n.callFrame.functionName,url:n.callFrame.url,samples:counts.get(n.id)??0}))
    .sort((a,b)=>b.samples-a.samples).slice(0,15);
  const name=shadow?'cached-shadow':'shadow-disabled';
  fs.writeFileSync(`${dir}/${name}.cpuprofile`,JSON.stringify(profile));
  fs.writeFileSync(`${dir}/${name}.json`,JSON.stringify({shadow,profileSamplingUs:10000,condition:'Supplementary 30-second D run with CPU sampling; not a primary acceptance benchmark.',...data,hotspots},null,2)+'\n');
  console.log(name,JSON.stringify({frame:data.benchmark.frameMs,gpu:data.benchmark.gpuMs,longTasks:data.longTasks,hotspots:hotspots.slice(0,4)}));
  await context.close();
 }
}finally{await browser.close();}
