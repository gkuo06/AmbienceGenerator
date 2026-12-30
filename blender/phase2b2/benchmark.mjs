import {chromium} from '@playwright/test';
import fs from 'node:fs';
import os from 'node:os';
const dir='artifacts/phase2b2/performance';fs.mkdirSync(dir,{recursive:true});
const browser=await chromium.launch({headless:true,channel:'chromium',args:['--use-angle=d3d11']});
const summary={browser:browser.version(),platform:process.platform,cpu:os.cpus()[0].model,
  protocol:'Three 60-second Camera D runs per variant; 180 warmup frames; 1440x900, DPR1, Balanced, motion enabled, 60 FPS app cap. Alternating order. No Cycles render during measurement.',runs:[]};
try{
  for(let round=1;round<=3;round++)for(const variant of round%2?['original','authored']:['authored','original']){
    const context=await browser.newContext({viewport:{width:1440,height:900},deviceScaleFactor:1,reducedMotion:'no-preference'});
    const page=await context.newPage();page.setDefaultTimeout(60000);
    await page.goto('http://127.0.0.1:4173/?test=1'+(variant==='original'?'&fireplace=original':''));
    await page.evaluate(()=>window.__cafe.assetsReady());
    const state=await page.evaluate(()=>window.__cafe.asset());
    if(state.state!==variant)throw new Error('Unexpected asset state '+JSON.stringify(state));
    await page.locator('#explore').click();
    const route=await page.evaluate(()=>window.__world.walkRoute([[0,0,-2.35]]));
    if(!route.every(r=>r.reached))throw new Error('D route failed');
    await page.keyboard.press('KeyE');
    await page.waitForFunction(()=>window.__cafe.stats().seat==='D'&&window.__cafe.stats().mode==='seated');
    await page.waitForFunction(()=>getComputedStyle(document.querySelector('#fade')).opacity==='0');
    const metadata=await page.evaluate(()=>({state:window.__world.snapshot(),asset:window.__cafe.asset(),scene:window.__world.fireplace()}));
    console.log('Timing',variant,'run',round,new Date().toISOString());
    const result=await page.evaluate(async()=>{
      const longTasks=[];const observer=new PerformanceObserver(list=>longTasks.push(...list.getEntries().map(e=>({start:e.startTime,duration:e.duration}))));
      observer.observe({type:'longtask',buffered:false});
      try{return {benchmark:await window.__cafe.benchmark({durationMs:60000,warmup:180,uncapped:false}),longTasks};}
      finally{observer.disconnect();}
    });
    const run={round,variant,at:new Date().toISOString(),...metadata,...result};
    if(run.benchmark.elapsedMs<60000||run.benchmark.width!==1440||run.benchmark.height!==900)throw new Error('Benchmark conditions failed');
    summary.runs.push(run);fs.writeFileSync(`${dir}/${variant}-${round}.json`,JSON.stringify(run,null,2)+'\n');
    fs.writeFileSync(dir+'/results.json',JSON.stringify(summary,null,2)+'\n');
    console.log(variant,round,JSON.stringify({frameMs:run.benchmark.frameMs,gaps:run.benchmark.gaps.over33_3ms,gpu:run.benchmark.gpuMs}));
    await context.close();
  }
}finally{await browser.close();}
