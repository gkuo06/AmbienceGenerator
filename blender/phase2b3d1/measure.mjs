/** Production-only comparison. Use a fresh destination, a visible hardware browser and one worker. */
import { survey, watchStorage, supports } from './survey.mjs';
import { execFileSync } from 'node:child_process';
import { traceStart, endurance } from './observe.mjs';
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
const trials=flags.has('--trials');
const overrides=process.argv.find(x=>x.startsWith('--probes='))?.slice(9);
const [width,height]=(process.argv.find(x=>x.startsWith('--size='))?.slice(7)??'1440x900').split('x').map(Number);
const port=4391;
const origin='http://127.0.0.1:'+port;
const writes=(p,value)=>fs.writeFileSync(path.join(out,p),Buffer.isBuffer(value)?value:JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const hash=data=>createHash('sha256').update(data).digest('hex');
const size={width,height};
if(process.env.CAFE_BENCH_DESKTOP!=='private')throw Error('Use background.py to launch on the private desktop.');
const server=await preview({build:{outDir:path.resolve(dist)},preview:{port,strictPort:true,host:'127.0.0.1'}});
fs.mkdirSync(out,{recursive:true});
const browser=await chromium.launch({headless:false,channel:'chromium',args:['--use-angle=d3d11','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-features=CalculateNativeWinOcclusion']});
const identify=(exe,args)=>{try{return execFileSync(exe,args,{windowsHide:true,encoding:'utf8'}).trim()}catch{return 'unknown'}};
const power=()=>identify('powercfg.exe',['/getactivescheme']);
const metadata={commit:identify('git',['rev-parse','HEAD']),power:power(),createdUTC:new Date().toISOString(),
  powerSupply:identify('powershell.exe',['-NoProfile','-Command','Add-Type -AssemblyName System.Windows.Forms; [Windows.Forms.SystemInformation]::PowerStatus.PowerLineStatus']),
  system:os.release(),logicalCores:os.cpus().length,ram:os.totalmem(),
  sourceDirty:!!identify('git',['status','--porcelain']),assetVersion:'hearth v2 / 2B.3D.1 v1',
  release:hash(fs.readFileSync(path.join(dist,'assets/hearth/phase2b3d1/v1/pair.glb'))),headless:false,backgroundDesktop:process.env.CAFE_BENCH_DESKTOP==='private',platform:process.platform,cpu:os.cpus()[0].model,browser:browser.version(),size,ratio:1,
  productionHash:hash(fs.readFileSync(path.join(dist,'index.html'))),duration:Number(duration),rounds:Number(rounds),variants:run};
console.log(metadata);
const variants={A:'original',B:'geometry',C:'baked',D:'optimized',H:'chair',E:'expanded',
  T:'optimized',R:'optimized',L:'optimized',U:'optimized',W:'optimized'};
const config=Object.fromEntries(Object.entries(variants).map(([k,v])=>[k,k==='A'?'':'&hearth='+v]));
let errors=[];
async function enter(variant,reducedMotion) {
  const context=await browser.newContext({viewport:size,deviceScaleFactor:1,reducedMotion});
  const page=await context.newPage();page.setDefaultTimeout(90000);
  if (reducedMotion==='reduce') await page.addInitScript(watchStorage);
  if('TRLUW'.includes(variant)) {
    assert(overrides);
    await page.route('**/assets/hearth/**', route=>{
      const file=new URL(route.request().url()).pathname.split('/').pop();
      if(variant==='W' && file.endsWith('.ktx2')) return route.abort();
      const prefix=variant==='T' && file.endsWith('.ktx2')?'etc':
        variant==='R' && file.endsWith('.ktx2')?'small':
        variant==='L' && ['indirect.png','silk.webp'].includes(file)?'small':
        variant==='U' && file==='silk.webp'?'full':null;
      return prefix?route.fulfill({path:path.resolve(overrides,prefix+'-'+file)}):route.continue();
    });
  }
  page.on('pageerror',error=>{errors.push(String(error));console.error(error)});
  page.on('console',m=>{if(m.type()==='warning'&&!m.text().includes('ReadPixels')) console.log(m.text().slice(0,180))});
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
    return {gpu:state.gpu,dpr:devicePixelRatio,quality:state.quality,ratio:state.pixelRatio,visibility:document.visibilityState,
      readyDraw:window.readyDraw,fireplace:window.__cafe.asset().state,hearth,
      resources,bodyBytes:resources.reduce((s,r)=>s+r.bytes,0),transferBytes:resources.reduce((s,r)=>s+r.transfer,0),
      assetBytes:resources.filter(r=>r.name.startsWith('/assets/')&&!/\.(js|css)$/.test(r.name)).reduce((s,r)=>s+r.bytes,0)};
  });
  info.inventory=await page.evaluate(survey);
  console.log('Ready',variant,info.gpu,info.hearth.state,info.readyDraw,info.assetBytes,info.quality);
  assert(!/swiftshader|llvmpipe|software|basic render|warp|unavailable/i.test(info.gpu),info.gpu);
  assert.equal(info.fireplace,'authored');assert.equal(info.hearth.state,variants[variant]);
  assert.equal(info.quality,'balanced');assert(Math.abs(info.ratio-1)<1e-6);assert(Math.abs(info.dpr-1)<1e-6);assert.equal(info.visibility,'visible');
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
  const {context,page,info}=await enter(variant,'reduce');
  const record={info,views:{},...(await page.evaluate(()=>({cameras:window.__cafe.cameras(),colliders:window.__world.colliders})))};
  async function shot(id) {
    const {png,...view}=await page.evaluate(()=>{
      const w=window.__world;
      return {png:window.__cafe.capture(),camera:window.__cafe.currentCamera(),snapshot:w.snapshot(),probe:w.fireplace()};
    });
    const data=Buffer.from(png.split(',')[1],'base64');
    writes(variant+'-'+id+'.png',data);record.views[id]={...view,sha256:hash(data)};
  }
  await shot('A');await walk(page);
  const approach=await page.evaluate(()=>{
    const result=window.__world.walkRoute([[0,0,-2.43]]);
    window.__world.face(-.826,-.31);
    return result;
  });
  assert(approach.every(r=>r.reached));
  await page.waitForFunction(()=>window.__cafe.currentCamera().target[0]>.6);
  await shot('Walk');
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
  const state=await page.evaluate(()=>({before:window.__world.snapshot(),probe:window.__world.fireplace().resources}));
  console.log('Timing',variant,round,mode,new Date().toISOString());
  const stop=flags.has('--trace') || (flags.has('--late-trace') && round===2) ? await traceStart(page,out,variant+'-'+mode+'-'+round) : null;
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
      const benchmark=await api.benchmark({durationMs:ms,warmup:180,uncapped});
      const range=i=>({min:Math.min(...draws.map(x=>x[i])),max:Math.max(...draws.map(x=>x[i])),mean:draws.reduce((n,x)=>n+x[i],0)/draws.length});
      return {benchmark,longTasks,turns,collisions,minZ,maxZ,calls:range(0),triangles:range(1)};
    }finally{change('');cancelAnimationFrame(handle);observer.disconnect()}
  },{mode,ms:Number(duration),uncapped});
  if(stop)result.trace=await stop(result);
  const b=result.benchmark;
  result.end=await page.evaluate(()=>({now:performance.now(),resources:performance.getEntriesByType('resource').length,
    heap:performance.memory?.usedJSHeapSize,snapshot:window.__world.snapshot()}));
  console.log('Result',variant,round,mode,b.fps.toFixed(2),b.frameMs.p95,b.frameMs.p99,b.gaps.over33_3ms,b.gpuMs?.median,result.turns);
  assert(b.width===size.width&&b.height===size.height&&b.elapsedMs>=Number(duration)&&!result.collisions);
  if(mode==='Walk')assert(result.turns>=Math.floor(Number(duration)/5500));
  assert.deepEqual(errors,[]);
  writes(variant+'-'+mode+'-'+round+'.json',{...metadata,variant,round,mode,info,...state,...result});
  await context.close();
}
try{
  if(flags.has('--grazing')){
    await (await import('./grazing.mjs')).inspect({run,enter,walk,writes,size});
  }else if(flags.has('--soak')){
    const {context,page,info}=await enter(run,'no-preference');
    await walk(page);await sit(page);
    const points=await endurance(page,Number(rounds),Number(duration),(i,s)=>{
      console.log('Endurance interval',i+1,s.at,s.usedSize,s.textures,s.geometries);
      writes('point-'+(i+1)+'.json',s);
    });
    writes('soak.json',{...metadata,info,points,finishedPower:power()});
    await context.close();
  }else if(flags.has('--cold')){
    const {context,page,info}=await enter(run,'no-preference');
    if(flags.has('--supports'))writes('supports.json',await page.evaluate(supports));
    writes(run+'-cold.json',{...metadata,info});
    await context.close();
  }else{
  if(!trials)for(const v of run)await capture(v);
  for(let i=1;i<=Number(rounds);i++){
    const order=[...run];order.push(...order.splice(0,Math.floor(order.length*(i-1)/Number(rounds))));
    for(const v of order){
      for(const mode of (flags.has('--walk')?['Walk']:flags.has('--seat')?['D']:i%2?['D','Walk']:['Walk','D'])){
        if(flags.has('--resume') && fs.existsSync(path.join(out,v+'-'+mode+'-'+i+'.json')))continue;
        await measure(v,i,mode);
      }
    }
  }
  }
  assert.deepEqual(errors,[]);
}finally{await browser.close();server.httpServer.close()}
