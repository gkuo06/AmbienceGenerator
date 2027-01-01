/** Playwright emulates active tabs. Use a separate private Chromium process
 * and its own anonymous DevTools pipe to observe the real visibility events.
 * No network debugging port or existing profile is used. */
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';

export async function visibility({chromium,origin,config,metadata,assert,writes}){
  const folder=process.env.CAFE_TEMP_PROFILE;
  assert(folder && process.env.CAFE_BENCH_DESKTOP==='private');
  const child=spawn(chromium.executablePath(),['--remote-debugging-pipe','--user-data-dir='+folder,
    '--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking',
    '--use-angle=d3d11','about:blank'],{windowsHide:true,stdio:['ignore','ignore','ignore','pipe','pipe']});
  const pending=new Map();
  let seq=0,buffer='';
  child.stdio[4].setEncoding('utf8');
  child.stdio[4].on('data',chunk=>{
    const packets=(buffer+chunk).split('\0');
    buffer=packets.pop();
    for(const packet of packets){
      if(!packet)continue;
      const reply=JSON.parse(packet);
      const job=pending.get(reply.id);
      if(!job)continue;
      pending.delete(reply.id);
      clearTimeout(job.timer);
      if(reply.error)job.reject(Error(reply.error.message));
      else job.resolve(reply.result);
    }
  });
  const send=(method,params={},sessionId)=>new Promise((resolve,reject)=>{
    const id=++seq;
    const timer=setTimeout(()=>{pending.delete(id);reject(Error('CDP timeout '+method))},45000);
    pending.set(id,{resolve,reject,timer});
    child.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0');
  });
  try{
    const version=await send('Browser.getVersion');
    const {targetId}=await send('Target.createTarget',{url:'about:blank'});
    const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
    const page=(method,params)=>send(method,params,sessionId);
    const evaluate=async expression=>{
      const r=await page('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
      if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
      return r.result.value;
    };
    const until=async expr=>{
      for(let i=0;i<200;i++){
        if(await evaluate(expr))return;
        await sleep(200);
      }
      throw Error('State timeout '+expr);
    };
    await page('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
    await page('Page.bringToFront');
    await page('Page.navigate',{url:origin+'/?test=1'+config.B});
    await until('window.__world?.runtime().complete');
    const gpu=await evaluate('window.__world.snapshot().gpu');
    assert(!/software|warp|llvmpipe|swiftshader/i.test(gpu));
    await evaluate(`document.querySelector('#explore').click();
      window.__world.walkRoute([[0,0,-2.35]]);
      document.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyE'}));true`);
    await until('window.__cafe.stats().seat==="D"');
    await sleep(1100);
    await page('Performance.enable');
    const snap=async()=>{
      const {metrics}=await page('Performance.getMetrics');
      const {TaskDuration:duty,Timestamp:seconds}=Object.fromEntries(metrics.map(t=>[t.name,t.value]));
      return {duty,seconds,...await evaluate(`({stats:window.__cafe.stats(),hidden:document.hidden,
        phase:window.__world.hearth().detail.seconds,requests:performance.getEntriesByType('resource').length})`),
        dom:await page('Memory.getDOMCounters'),memory:await page('Runtime.getHeapUsage')};
    };
    await evaluate(`window.changes=[];
      document.addEventListener('visibilitychange',()=>window.changes.push([document.visibilityState,window.__cafe.stats().draws,performance.now()]));
      true`);
    const first=await snap();
    assert(!first.hidden && first.stats.active && first.stats.seat==='D');
    const other=await send('Target.createTarget',{url:'about:blank',newWindow:false});
    await send('Target.activateTarget',{targetId:other.targetId});
    await sleep(400);
    if(!await evaluate('document.hidden')){
      const {windowId}=await send('Browser.getWindowForTarget',{targetId});
      await send('Browser.setWindowBounds',{windowId,bounds:{windowState:'minimized'}});
    }
    await until('document.hidden');
    const before=await snap();
    await sleep(12000);
    const after=await snap();
    const {windowId}=await send('Browser.getWindowForTarget',{targetId});
    await send('Browser.setWindowBounds',{windowId,bounds:{windowState:'normal'}});
    await send('Target.activateTarget',{targetId});
    await page('Page.bringToFront');
    await until('!document.hidden&&window.__cafe.stats().draws>'+after.stats.draws);
    const resumed=await snap();
    const changes=await evaluate('window.changes');
    const samples=[{label:'hidden',before,after,draws:after.stats.draws-before.stats.draws,
      mainDutyPct:100*(after.duty-before.duty)/(after.seconds-before.seconds)}];
    console.log('Native tab',changes,'submissions',samples[0].draws);
    writes('hidden.json',{...metadata,gpu,version:version.product,first,samples,changes,resumed});
    assert(before.hidden && after.hidden && !resumed.hidden && changes.some(row=>row[0]==='hidden'));
    assert(samples[0].draws===0 && before.phase===after.phase && resumed.stats.active);
  }finally{
    const done=new Promise(resolve=>child.once('exit',resolve));
    await send('Browser.close').catch(()=>{});
    const timer=setTimeout(()=>{if(child.exitCode===null)child.kill()},5000);
    if(child.exitCode===null)await done;
    clearTimeout(timer);
  }
}
