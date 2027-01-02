/** Production-only comparison. Use a fresh destination, a hardware browser on the private desktop and one worker. */
import { survey, watchStorage, supports } from '../phase2b3d1/survey.mjs';
import { execFileSync } from 'node:child_process';
import { traceStart, endurance } from '../phase2b3d1/observe.mjs';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { chromium } from '@playwright/test';
import { preview } from 'vite';

const [dist,out,run='A',rounds='3',duration='60000']=process.argv.slice(2);
const flags=new Set(process.argv.slice(7));
const uncapped=flags.has('--uncapped');

const [width,height]=(process.argv.find(x=>x.startsWith('--size='))?.slice(7)??'1440x900').split('x').map(Number);
const port=4392;
const origin='http://127.0.0.1:'+port;
const writes=(p,value)=>fs.writeFileSync(path.join(out,p),Buffer.isBuffer(value)?value:JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const hash=data=>createHash('sha256').update(data).digest('hex');
const size={width,height};
if(process.env.CAFE_BENCH_DESKTOP!=='private')throw Error('Use background.py to launch on the private desktop.');
const server=await preview({build:{outDir:path.resolve(dist)},preview:{port,strictPort:true,host:'127.0.0.1'}});
fs.mkdirSync(out,{recursive:true});
const openBrowser=()=>chromium.launch({headless:false,channel:'chromium',args:['--use-angle=d3d11','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-features=CalculateNativeWinOcclusion']});
let browser=await openBrowser();
const identify=(exe,args)=>{try{return execFileSync(exe,args,{windowsHide:true,encoding:'utf8'}).trim()}catch{return 'unknown'}};
const power=()=>identify('powercfg.exe',['/getactivescheme']);
const metadata={commit:identify('git',['rev-parse','HEAD']),power:power(),createdUTC:new Date().toISOString(),
  powerSupply:identify('powershell.exe',['-NoProfile','-Command','Add-Type -AssemblyName System.Windows.Forms; [Windows.Forms.SystemInformation]::PowerStatus.PowerLineStatus']),
  system:os.release(),logicalCores:os.cpus().length,ram:os.totalmem(),
  sourceDirty:!!identify('git',['status','--porcelain']),assetVersion:'2B.3F / entry v1 + 3E v1 + 3D.1 v1',
  release:hash(fs.readFileSync(path.join(dist,'assets/hearth/phase2b3d1/v1/pair.glb'))),headless:false,backgroundDesktop:process.env.CAFE_BENCH_DESKTOP==='private',platform:process.platform,cpu:os.cpus()[0].model,browser:browser.version(),size,ratio:1,
  productionHash:hash(fs.readFileSync(path.join(dist,'index.html'))),duration:Number(duration),rounds:Number(rounds),variants:run};
console.log(metadata);

const variants={O:'original',A:'fireside',B:'progressive',C:'progressive',D:'progressive',E:'progressive',L:'progressive',H:'progressive',U:'progressive'};
const presets={B:'balanced',C:'auto',D:'balanced',E:'balanced',L:'low',H:'high',U:'ultra'};
const config=Object.fromEntries(Object.entries(variants).map(([k,v])=>[k,'&hearth='+v+(presets[k]?'&quality='+presets[k]+'&rate='+(k==='D'?30:k==='E'?24:60):'')]));

import {observeStartup,startupReport} from './startup.mjs';
const west = flags.has('--west') ? await import('../phase2b3g1/qualify.mjs') : null;
if(west) {
  west.configure({config,variants,presets,flags,metadata,dist});
}
async function startup(){
  let first=true;
  for(let i=1;i<=Number(rounds);i++)for(const v of (i%2?[...run]:[...run].reverse())){
    let launch=performance.now();
    if(!first){await browser.close();launch=performance.now();browser=await openBrowser()}
    const launchMs=first?null:performance.now()-launch;first=false;
    let context;
    for(const scenario of (flags.has('--survey')?['fresh','context','warm']:['fresh','context','warm','cold','50','10'])){
      if(!['warm','cold'].includes(scenario)){
        await context?.close();
        context=await browser.newContext({viewport:size,deviceScaleFactor:1});
        await context.addInitScript(observeStartup);
        if(west)await context.addInitScript(west.observeTextures);
      }
      const page=await context.newPage();
      page.setDefaultTimeout(140000);
      page.on('pageerror',err=>console.error(err));
      const cdp=await context.newCDPSession(page);
      await cdp.send('Network.enable');
      if(scenario==='cold')await cdp.send('Network.clearBrowserCache');
      const speed=Number(scenario)||0,latency=speed===10?85:speed?40:0;
      if(speed)await cdp.send('Network.emulateNetworkConditions',{offline:false,latency,downloadThroughput:speed*125000,uploadThroughput:speed*25000});
      const url=origin+'/?test=1'+config[v];
      await page.goto(url,{waitUntil:'commit'});
      await page.waitForFunction(()=>window.bootProbe.end);
      const row=await page.evaluate(startupReport);
      if(west)row.storage=await page.evaluate(()=>window.westAllocations);
      writes([v,i,scenario].join('-')+'.json',{...metadata,v,i,scenario,launchMs:scenario==='fresh'?launchMs:null,speed,latency,...row});
      console.log(v,i,scenario,Math.round(row.early),row.end,row.essential,row.total,row.received,row.state,row.calls.sort((a,b)=>b[2]-a[2]).slice(0,5));
      assert(!/swiftshader|llvmpipe|software|basic render|warp|unavailable/i.test(row.gpu),row.gpu);
      if(v!=='O')assert.equal(row.state,variants[v]);
      if(v==='A'&&flags.has('--poster')&&scenario==='context'&&i===1){
        await page.setViewportSize({width:3584,height:1008});
        // Baseline caps the long edge at 1920. Use its High setting for a native wide capture.
        await page.locator('#quality').evaluate(e=>{e.value='high';e.dispatchEvent(new Event('change'))});
        await page.waitForFunction(()=>document.querySelector('canvas').width===3584);
        await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
        const png=await page.evaluate(()=>window.__cafe.capture());
        writes('wide.png',Buffer.from(png.split(',')[1],'base64'));
      }
      await page.close();
    }
    await context.close();
  }
}

let errors=[];
async function enter(variant,reducedMotion) {
  const context=await browser.newContext({viewport:size,deviceScaleFactor:1,reducedMotion});
  const page=await context.newPage();page.setDefaultTimeout(90000);
  if (reducedMotion==='reduce') await page.addInitScript(watchStorage);
  page.on('pageerror',error=>{errors.push(String(error));console.error(error)});
  page.on('console',m=>{if(m.type()==='error'){errors.push(m.text());console.error(m.text())}else if(m.type()==='warning'&&!m.text().includes('ReadPixels')) console.log(m.text().slice(0,180))});
  await page.addInitScript(()=>{
    function wait(){
      if(!window.__cafe)return requestAnimationFrame(wait);
      window.__cafe.assetsReady().then(()=>{
        const start=window.__cafe.stats().draws;
        const done=()=>{if(window.__cafe.stats().draws>start)window.readyDraw=performance.now();else requestAnimationFrame(done)};
        requestAnimationFrame(done);
      });
    }
    requestAnimationFrame(wait);
  });
  await page.goto(origin+'/?test=1'+config[variant]);
  await page.waitForFunction(()=>window.readyDraw);
  const info=await page.evaluate(()=>{
    const w=window.__world, state=w.snapshot();
    const resources=[...performance.getEntriesByType('navigation'),...performance.getEntriesByType('resource')].map(r=>({
      name:new URL(r.name).pathname,bytes:r.encodedBodySize,transfer:r.transferSize,duration:r.duration}));
    const hearth=w.hearth?.()??{state:'original'};
    return {gpu:state.gpu,hardware:{width:screen.width,height:screen.height,api:document.querySelector('#world').getContext('webgl2').getParameter(7938)},runtime:w.runtime(),buffer:[window.__cafe.stats().width,window.__cafe.stats().height],gpuName:state.gpu,dpr:devicePixelRatio,quality:state.quality,ratio:state.pixelRatio,visibility:document.visibilityState,
      readyDraw:window.readyDraw,fireplace:window.__cafe.asset().state,hearth,
      resources,bodyBytes:resources.reduce((s,r)=>s+r.bytes,0),transferBytes:resources.reduce((s,r)=>s+r.transfer,0),
      assetBytes:resources.filter(r=>r.name.startsWith('/assets/')&&!/\.(js|css)$/.test(r.name)).reduce((s,r)=>s+r.bytes,0)};
  });
  info.inventory=await page.evaluate(survey);
  console.log('Ready',variant,info.gpu,info.hearth.state,info.readyDraw,info.assetBytes,info.quality);
  assert(!/swiftshader|llvmpipe|software|basic render|warp|unavailable/i.test(info.gpu),info.gpu);
  assert.equal(info.fireplace,'authored');assert.equal(info.hearth.state,variants[variant]);
  assert.equal(info.quality,presets[variant]??'balanced');assert(Math.abs(info.dpr-1)<1e-6);assert.equal(info.visibility,'visible');
  if(presets[variant]){
    assert.equal(info.runtime.stage,'ready');
    if(west) west.check(variant,info);
    else assert.equal(Object.keys(info.runtime.finishes).length,5);
  }
  return {context,page,info};
}
async function walk(page){
  await page.locator('#explore').click();
  await page.waitForFunction(()=>window.__world.snapshot().mode==='walking');
}
async function sit(page){
  const result=await page.evaluate(()=>window.__world.walkRoute([[0,0,-2.35]]));
  assert(result.every(r=>r.reached));
  await page.keyboard.press('KeyE');
  await page.waitForFunction(()=>window.__cafe.stats().seat==='D'&&window.__cafe.stats().mode==='seated'&&getComputedStyle(document.querySelector('#fade')).opacity==='0');
}

async function capture(variant){
  const {context,page,info}=await enter(variant,flags.has('--live')?'no-preference':'reduce');
  if(flags.has('--cold'))writes(variant+'-cold.json',{...metadata,info});
  const record={info,views:{},...(await page.evaluate(()=>({cameras:window.__cafe.cameras(),colliders:window.__world.colliders})))};
  async function shot(id) {
    const {png,...view}=await page.evaluate(()=>{
      const w=window.__world;
      return {png:window.__cafe.capture(),camera:window.__cafe.currentCamera(),snapshot:w.snapshot(),probe:w.fireplace()};
    });
    const data=Buffer.from(png.split(',')[1],'base64');
    writes(variant+'-'+id+'.png',data);record.views[id]={...view,sha256:hash(data)};
  }
  if(flags.has('--short')){
    await walk(page);await sit(page);await shot('D');
    await page.waitForTimeout(760);await shot('D2');
    writes(variant+'-capture.json',record);await context.close();return;
  }
  await shot('A');await page.screenshot({path:path.join(out,variant+'-UI.png')});await walk(page);
  const approach=await page.evaluate(()=>{
    const result=window.__world.walkRoute([[0,0,-2.43]]);
    window.__world.face(-.826,-.31);
    return result;
  });
  assert(approach.every(r=>r.reached));
  await page.waitForFunction(()=>window.__cafe.currentCamera().target[0]>.6);
  await shot('Walk');
  const poses={
    Aisle:[[0,1.66,1.42],[0,1.39,-5.55]],
    Other:[[1.73,1.14,-3.45],[-.55,1.04,-5.34]],
    Table:[[-.62,.99,-3.66],[-.035,.586,-4.115]],
    Stone:[[-.73,.88,-4.27],[.03,.78,-5.46]],
    Low:[[1.035,.226,-2.30],[1.48,.112,-3.37]],
    // The live fade has two poses. Sample the otherwise hidden sweep for clipping.
    Early:[.25],Mid:[.5],Late:[.75],
  };
  for (const [key,args] of Object.entries(poses)){
    const {png,...view}=await page.evaluate(args=>window.__world.inspect(...args),args);
    const data=Buffer.from(png.split(',')[1],'base64');
    writes(variant+'-'+key+'.png',data);record.views[key]={...view,sha256:hash(data)};
  }
  {
    async function inspect(route,yaw,pitch,id){
      const points=await page.evaluate(async ({route,yaw,pitch})=>{
        const points=window.__world.walkRoute(route);
        window.__world.face(yaw,pitch);
        for(let i=0;i<4;i++)await new Promise(requestAnimationFrame);
        return points;
      },{route,yaw,pitch});
      assert(points.every(point=>point.reached),JSON.stringify(points));
      // A fixed number of callbacks can all precede the next actual camera update.
      await page.waitForFunction(({yaw,pitch})=>{
        const m=window.__cafe.currentCamera().worldMatrix;
        return Math.abs(m[8]-Math.sin(yaw)*Math.cos(pitch))<1e-6 &&
          Math.abs(m[9]+Math.sin(pitch))<1e-6 &&
          Math.abs(m[10]-Math.cos(yaw)*Math.cos(pitch))<1e-6;
      },{yaw,pitch});
      if(id)await shot(id);
    }
    await inspect([[1.64,0,-2.30]],-.06,-.88,'Cloth');
    await inspect([[2.95,0,-2.31],[2.95,0,-3.52]],1.56,-1.02,'Foot');
    await inspect([[3.60,0,-3.39]],.499,-.178,'Shelf');
    await inspect([[4.17,0,-4.58]],-.04,-.20,'Bay');
    await inspect([[3.60,0,-4.62],[2.43,0,-4.62]],.05,-.247,'Detail');
    await inspect([[3.60,0,-4.62],[3.60,0,-2.31],[0,0,-2.43],[-1.60,0,-2.35]],.04,-.85,'Fen');
    await inspect([[0,0,-2.43]],-.826,-.31);
  }
  await sit(page);await shot('D');
  if(flags.has('--live')){
    await page.waitForTimeout(420);
    await shot('D2');
  }
  if(variant==='C' && flags.has('--physical')){
    const geometry=await page.evaluate(()=>{
      const scene=window.__world.scene, shapes=[];
      const gather=(mesh,matrix=mesh.matrixWorld,id=mesh.name)=>{
        const g=mesh.geometry;
        const p=g.attributes.position;
        const points=[];
        for(let i=0;i<p.count;i++){
          const v=mesh.position.clone().fromBufferAttribute(p,i).applyMatrix4(matrix);
          points.push([v.x,-v.z,v.y].map(a=>+a.toFixed(7)));
        }
        const indices=g.index?Array.from(g.index.array):Array.from({length:p.count},(_,i)=>i);
        const spans=mesh.userData.spans??[{name:id,start:0,count:indices.length}];
        shapes.push({id,points,indices,spans});
      };
      scene.updateMatrixWorld(true);
      scene.getObjectByName('Winter salon').traverse(o=>{if(o.isMesh&&!o.material.transparent)gather(o)});
      scene.getObjectByName('Authored_Fireplace').traverse(o=>{if(o.isMesh)gather(o,o.matrixWorld,o.material.name)});
      const placements={};
      for(const name of ['Fauteuil','Fen','Est','Rayon'])placements[name]=scene.getObjectByName(name).matrixWorld.toArray();
      scene.traverseVisible(o=>{
        if(o.isInstancedMesh && o.material.map?.name==='Salon / boards'){
          const m=o.matrixWorld.clone();o.getMatrixAt(0,m);m.premultiply(o.matrixWorld);
          gather(o,m,'floor');
        }
      });
      return {shapes,placements};
    });
    const {gzipSync}=await import('node:zlib');
    writes('surfaces.json.gz',gzipSync(JSON.stringify(geometry)));
  }
  await page.locator('#stand').click();
  await page.waitForFunction(()=>window.__world.snapshot().mode==='walking');
  const toF=await page.evaluate(()=>window.__world.walkRoute([[-2.68,0,-2.32],[0,0,-2.32],[0,0,4.64],[2.7175,0,4.64],[2.7175,0,4.385]]));
  assert(toF.every(p=>p.reached),JSON.stringify(toF));
  await page.keyboard.press('KeyE');
  await page.waitForFunction(()=>window.__cafe.stats().seat==='F'&&window.__cafe.stats().mode==='seated');
  await shot('F');
  writes(variant+'-capture.json',record);
  await context.close();
}

async function measure(variant,round,mode) {
  const {context,page,info}=await enter(variant,'no-preference');
  await walk(page);
  if(mode==='D')await sit(page);
  else if(west && mode!=='Walk')await west.pose(page,mode,sit);
  const state=await page.evaluate(()=>({before:window.__world.snapshot(),probe:window.__world.fireplace().resources}));
  if(west)state.camera=await page.evaluate(()=>window.__cafe.currentCamera());
  console.log('Timing',variant,round,mode,new Date().toISOString());
  const perf=await page.context().newCDPSession(page);
  await perf.send('Performance.enable');
  const sample=async()=>Object.fromEntries((await perf.send('Performance.getMetrics')).metrics.map(t=>[t.name,t.value]));
  const metrics=await sample();
  const stop=flags.has('--trace') || (flags.has('--late-trace') && round===2) ? await traceStart(page,out,variant+'-'+mode+'-'+round) : null;
  const ticks=west && stop ? await west.cadence(page) : null;
  const result=await page.evaluate(async({mode,ms,uncapped})=>{
    const api=window.__cafe,w=window.__world;
    const longTasks=[],draws=[];
    const observer=new PerformanceObserver(list=>longTasks.push(...list.getEntries().map(e=>({start:e.startTime,duration:e.duration}))));
    observer.observe({type:'longtask',buffered:false});
    let key='',handle,turns=0,previous=-1,collisions=0,minZ=Infinity,maxZ=-Infinity;
    function change(next){
      if(key)document.dispatchEvent(new KeyboardEvent('keyup',{code:key}));
      key=next;
      if(key)document.dispatchEvent(new KeyboardEvent('keydown',{code:key}));
    }
    function track(){
      const s=api.stats();
      if(previous!==s.draws){
        previous=s.draws;
        if(mode==='Walk'){
          const state=w.snapshot(),z=state.position[2];
          if(state.colliding)collisions++;
          minZ=Math.min(minZ,z);maxZ=Math.max(maxZ,z);
          if(key==='KeyW'&&z< -2.45){change('KeyS');turns++}
          else if(key==='KeyS'&&z>4.25){change('KeyW');turns++}
        }
        if(s.draws%15===0)draws.push([s.calls,s.triangles]);
      }
      handle=requestAnimationFrame(track);
    }
    if(mode==='Walk'){w.face(0,-.065);change('KeyW')}
    track();
    try{
      const benchmark=await api.benchmark({durationMs:ms,warmup:mode==='D'?(api.stats().seatedRate||60)*3:180,uncapped});
      const range=i=>({min:Math.min(...draws.map(x=>x[i])),max:Math.max(...draws.map(x=>x[i])),mean:draws.reduce((n,x)=>n+x[i],0)/draws.length});
      return {benchmark,longTasks,turns,collisions,minZ,maxZ,calls:range(0),triangles:range(1)};
    }finally{change('');cancelAnimationFrame(handle);observer.disconnect()}
  },{mode,ms:Number(duration),uncapped});
  if(stop)result.trace=await stop(result);
  if(ticks)writes(variant+'-'+mode+'-'+round+'.ticks.json.gz',await ticks());
  const last=await sample();
  result.mainThread={metrics,last,mainDutyPct:100*(last.TaskDuration-metrics.TaskDuration)/(last.Timestamp-metrics.Timestamp)};
  await perf.detach();
  const b=result.benchmark;
  result.gpuMsPerSecond=b.gpuMs ? b.gpuMs.mean*b.fps : null;
  if(west)result.finishedSupply=identify('powershell.exe',['-NoProfile','-Command','Add-Type -AssemblyName System.Windows.Forms; [Windows.Forms.SystemInformation]::PowerStatus.PowerLineStatus']);
  result.end=await page.evaluate(()=>({now:performance.now(),resources:performance.getEntriesByType('resource').length,
    heap:performance.memory?.usedJSHeapSize,runtime:window.__world.runtime(),snapshot:window.__world.snapshot()}));
  console.log('Result',variant,round,mode,b.fps.toFixed(2),b.frameMs.p95,b.frameMs.p99,b.gaps.over33_3ms,b.gpuMs?.median,result.turns);
  assert(Math.abs(b.width/b.height-size.width/size.height)<.005&&b.elapsedMs>=Number(duration)&&!result.collisions);
  if(mode==='Walk')assert(result.turns>=Math.floor(Number(duration)/5500));
  assert.deepEqual(errors,[]);
  writes(variant+'-'+mode+'-'+round+'.json',{...metadata,variant,round,mode,info,...state,...result});
  await context.close();
}
async function trials(){
  for(let i=1;i<=Number(rounds);i++){
    const order=[...run];order.push(...order.splice(0,Math.floor(order.length*(i-1)/Number(rounds))));
    for(const v of order){
      for(const mode of (flags.has('--walk')?['Walk']:flags.has('--seat')||v==='D'||v==='E'?['D']:i%2?['D','Walk']:['Walk','D'])){
        if(flags.has('--resume') && fs.existsSync(path.join(out,v+'-'+mode+'-'+i+'.json')))continue;
        await measure(v,i,mode);
      }
    }
  }
}
async function soak(){
  const {context,page,info}=await enter(run,'no-preference');
  await walk(page);await sit(page);
  const points=await endurance(page,Number(rounds),Number(duration),(i,s)=>{
    console.log('Endurance interval',i+1,s.at,s.usedSize,s.textures,s.geometries);
    writes('point-'+(i+1)+'.json',s);
  });
  writes('soak.json',{...metadata,info,points,finishedPower:power(),runtime:await page.evaluate(()=>window.__world.runtime())});
  await context.close();
}

import { isolate, lifecycle, sequence } from './diagnostics.mjs';
try{
  if(west && !flags.has('--startup')) await west.runSuite({enter,measure,flags,metadata,run,rounds,writes,hash,out});
  else if(flags.has('--hidden')){
    await browser.close();
    const {visibility}=await import('./visibility.mjs');
    await visibility({chromium,origin,config,metadata,assert,writes});
  }else if(flags.has('--startup'))await startup();
  else if(flags.has('--capture'))for(const v of run)await capture(v);
  else if(flags.has('--soak'))await soak();
  else if(flags.has('--isolate'))await isolate({enter,walk,sit,duration,writes,metadata,run});
  else if(flags.has('--lifecycle'))await lifecycle({enter,walk,sit,writes,metadata,assert});
  else if(flags.has('--sequence'))await sequence({browser,origin,config,writes,metadata,assert,enter});
  else await trials();
  assert.deepEqual(errors,[]);
} finally { await browser.close();server.httpServer.close() }
