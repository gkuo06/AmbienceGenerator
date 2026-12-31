/** Only for dedicated diagnostics. Never wrap WebGL or start tracing in the timed matrix. */
import assert from 'node:assert/strict';
import { createGzip } from 'node:zlib';
import { createWriteStream } from 'node:fs';
import { finished } from 'node:stream/promises';
import path from 'node:path';

// Keep sanitized timestamps, process/thread IDs and event names. Drop paths, arguments,
// object snapshots and source text. Trace buffers are finite, so test calibration explicitly.
export async function traceStart(page,out,tag){
  const session=await page.context().newCDPSession(page);
  const file=createWriteStream(path.join(out,tag+'.ndjson.gz'),{flags:'wx'});
  const compressed=createGzip({level:3});
  compressed.pipe(file);
  const events=[],counts={},threads={};
  let anchor,anchorThread;
  let received=0, lost=false;
  session.on('Tracing.dataCollected',({value})=>{
    let chunk='';
    for(const {name,cat,ph,ts,dur=0,pid,tid,args} of value){
      received++;
      if(ph==='M'&&name==='thread_name')threads[pid+'/'+tid]=args.name;
      if(name==='HearthClockStart'){anchor=ts;anchorThread=pid+'/'+tid}
      if (ph==='M'||ph==='X'||/HearthClock|BeginFrame|DroppedFrame|DrawFrame|SwapBuffers|PipelineReporter/.test(name)){
        counts[name]=(counts[name]??0)+1;
        if(ph!=='M' && (dur>1000||/GC|AnimationFrame|BeginFrame|DroppedFrame|DrawFrame|SwapBuffers|HearthClock|Compile|Upload/i.test(name))){
          const evt=[Math.round(ts),dur,pid,tid,name,ph];
          events.push(evt);
          chunk+=JSON.stringify(evt)+'\n';
        }
      }
    }
    if(chunk)compressed.write(chunk);
  });
  const done=new Promise(resolve=>session.once('Tracing.tracingComplete',e=>{lost=e.dataLossOccurred??false;resolve()}));
  await session.send('Tracing.start',{categories:'toplevel,devtools.timeline,blink.user_timing,v8,gpu,viz,disabled-by-default-devtools.timeline.frame',
    options:'record-until-full',transferMode:'ReportEvents'});
  const start=await page.evaluate(()=>{
    const state=window.traceProbe={api:{},delays:[],visibility:[],frames:0,resources:performance.getEntriesByType('resource').length};
    const proto=WebGL2RenderingContext.prototype;
    for(const name of ['linkProgram','compileShader','texImage2D','texStorage2D','texSubImage2D','compressedTexSubImage2D',
      'createTexture','createBuffer','bufferData','readPixels','finish']){
      const fn=proto[name];
      proto[name]=function(...args){state.api[name]=(state.api[name]??0)+1;return fn.apply(this,args)};
    }
    document.addEventListener('visibilitychange',()=>state.visibility.push([performance.now(),document.visibilityState]));
    let last;
    function frame(t){
      const now=performance.now();
      if(last && (now-last[1]>25||t-last[0]>25||now-t>25))state.delays.push({start:last[0],priorCallback:last[1],t,now});
      last=[t,now];state.frames++;
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
    return performance.mark('HearthClockStart').startTime;
  });
  let last=performance.now();
  const drift=[];
  const ticker=setInterval(()=>{
    const now=performance.now();
    if(now-last>50)drift.push({start:Date.now()-(now-last),ms:now-last});
    last=now;
  },10);
  return async(result)=>{
    clearInterval(ticker);
    const probe=await page.evaluate(()=>({...window.traceProbe,epoch:performance.timeOrigin,
      newResources:performance.getEntriesByType('resource').length-window.traceProbe.resources,
      end:performance.mark('HearthClockEnd').startTime}));
    await session.send('Tracing.end');await done;
    compressed.end();await finished(file);await session.detach();
    const sync=anchor/1000-start;
    const stop=events.find(r=>r[4]==='HearthClockEnd');
    const driftMs=stop?stop[0]/1000-probe.end-sync:null;
    const calibrated=Number.isFinite(sync)&&driftMs!==null&&Math.abs(driftMs)<2;
    const gaps=result.benchmark.gaps.events.map(g=>{
      const begin=g.timestamp-g.ms, end=g.timestamp;
      const callbacks=probe.delays.filter(r=>r.now>=begin-2&&r.start<=end+2).slice(0,6);
      const overlap=calibrated?events.filter(([ts,dur])=>ts/1000-sync<end+2&&(ts+dur)/1000-sync>begin-2):[];
      const longest=overlap.filter(r=>r[1]>=1000).sort((a,b)=>b[1]-a[1]).slice(0,18)
        .map(([ts,dur,pid,tid,name])=>({name,thread:threads[pid+'/'+tid]??pid+'/'+tid,ms:dur/1000,at:ts/1000-sync}));
      const count=re=>overlap.filter(r=>re.test(r[4])).length;
      return {...g,callbacks,longest,animation:count(/FireAnimationFrame/),gc:count(/GC/),
        beginFrames:count(/BeginFrame/),gpu:count(/Gpu|GPU|SwapBuffers/),
        hostDelays:drift.filter(d=>d.start+d.ms>=probe.epoch+begin-2&&d.start<=probe.epoch+end+2)};
    });
    return {received,lost,calibrated,anchor,anchorThread,start,driftMs,threads,counts,probe,drift,gaps};
  };
}

export async function endurance(page,minutes,interval,checkpoint){
  assert(minutes>=1&&interval>=1000&&interval<=120000);
  const client=await page.context().newCDPSession(page);
  const points=[];
  for(let i=0;i<minutes;i++){
    const sample=await page.evaluate(async ms=>{
      const api=window.__cafe;
      const b=await api.benchmark({durationMs:ms,warmup:10,uncapped:false});
      return {at:performance.now(),textures:b.textures,geometries:b.geometries,
        gpu:b.gpuMs?.median,fps:b.fps,p99:b.frameMs.p99,max:b.frameMs.max,over33:b.gaps.over33_3ms,
        requests:performance.getEntriesByType('resource').length,triangles:b.triangles,calls:b.drawCalls};
    },interval);
    points.push({...sample,...await client.send('Runtime.getHeapUsage'),...await client.send('Memory.getDOMCounters')});
    checkpoint(i,points.at(-1));
  }
  await client.detach();
  return points;
}
