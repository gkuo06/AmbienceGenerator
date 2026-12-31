/** Production-only comparison. Use a fresh destination, a visible hardware browser and one worker. */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { chromium } from '@playwright/test';
import { preview } from 'vite';

const [dist,out,run='A',rounds='3',duration='60000']=process.argv.slice(2);
const materialProbe=run==='GB';
const port=4391;
const origin='http://127.0.0.1:'+port;
const writes=(p,value)=>fs.writeFileSync(path.join(out,p),Buffer.isBuffer(value)?value:JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const hash=data=>createHash('sha256').update(data).digest('hex');
const size={width:1440,height:900};
if(process.env.CAFE_BENCH_DESKTOP!=='private')throw Error('Use background.py to launch on the private desktop.');
const server=await preview({build:{outDir:path.resolve(dist)},preview:{port,strictPort:true,host:'127.0.0.1'}});
fs.mkdirSync(out,{recursive:true});
const browser=await chromium.launch({headless:false,channel:'chromium',args:['--use-angle=d3d11','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-features=CalculateNativeWinOcclusion']});
const metadata={headless:false,backgroundDesktop:process.env.CAFE_BENCH_DESKTOP==='private',platform:process.platform,cpu:os.cpus()[0].model,browser:browser.version(),size,ratio:1,
  productionHash:hash(fs.readFileSync(path.join(dist,'index.html'))),duration:Number(duration),rounds:Number(rounds),variants:run};
console.log(metadata);
const config={G:'&hearth=geometry',A:'',B:'&hearth=geometry',C:'&hearth=baked'};
let errors=[];
async function enter(variant,reducedMotion) {
  const context=await browser.newContext({viewport:size,deviceScaleFactor:1,reducedMotion});
  const page=await context.newPage();page.setDefaultTimeout(90000);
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
  console.log('Ready',variant,info.gpu,info.hearth.state,info.readyDraw,info.assetBytes,info.quality);
  assert(!/swiftshader|llvmpipe|software|basic render|warp|unavailable/i.test(info.gpu),info.gpu);
  assert.equal(info.fireplace,'authored');assert.equal(info.hearth.state,({G:'geometry',A:'original',B:'geometry',C:'baked'})[variant]);
  assert.equal(info.quality,'balanced');assert(Math.abs(info.ratio-1)<1e-6);assert(Math.abs(info.dpr-1)<1e-6);assert.equal(info.visibility,'visible');
  if(variant==='G'){
    // Test harness only. Keep the B mesh, lighting, shader family and full fetch, remove
    // its texture reads before warmup. This is a shading probe, never a shipped mode.
    const count=await page.evaluate(()=>{
      const found=new Set();
      window.__world.scene.getObjectByName('HearthStudy').traverse(o=>{
        if(!o.isMesh||found.has(o.material))return;
        const m=o.material;
        found.add(m);
        for(const key of ['map','normalMap','roughnessMap','metalnessMap','emissiveMap'])m[key]=null;
        m.color.setRGB(.22,.14,.08);m.roughness=.6;m.metalness=0;m.emissive.set(0);m.needsUpdate=true;
      });
      return found.size;
    });
    assert.equal(count,1);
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
  if(process.argv.includes('--shelf')){
    async function inspect(route,yaw,pitch,id){
      const points=await page.evaluate(async ({route,yaw,pitch})=>{
        const points=window.__world.walkRoute(route);
        window.__world.face(yaw,pitch);
        for(let i=0;i<4;i++)await new Promise(requestAnimationFrame);
        return points;
      },{route,yaw,pitch});
      assert(points.every(point=>point.reached),JSON.stringify(points));
      if(id)await shot(id);
    }
    await inspect([[3.60,0,-2.31],[3.60,0,-3.39]],.499,-.178,'Shelf');
    await inspect([[3.60,0,-4.62],[2.43,0,-4.62]],.05,-.247,'Detail');
    await inspect([[3.60,0,-4.62],[3.60,0,-2.31],[0,0,-2.43]],-.826,-.31);
  }
  await sit(page);await shot('D');
  writes(variant+'-capture.json',record);
  await context.close();
}
async function measure(variant,round,mode) {
  const {context,page,info}=await enter(variant,'no-preference');
  await walk(page);
  if(mode==='D')await sit(page);
  const state=await page.evaluate(()=>({before:window.__world.snapshot(),probe:window.__world.fireplace().resources}));
  console.log('Timing',variant,round,mode,new Date().toISOString());
  const result=await page.evaluate(async({mode,ms})=>{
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
      const benchmark=await api.benchmark({durationMs:ms,warmup:180,uncapped:false});
      const range=i=>({min:Math.min(...draws.map(x=>x[i])),max:Math.max(...draws.map(x=>x[i])),mean:draws.reduce((n,x)=>n+x[i],0)/draws.length});
      return {benchmark,longTasks,turns,collisions,minZ,maxZ,calls:range(0),triangles:range(1)};
    }finally{change('');cancelAnimationFrame(handle);observer.disconnect()}
  },{mode,ms:Number(duration)});
  const b=result.benchmark;
  console.log('Result',variant,round,mode,b.fps.toFixed(2),b.frameMs.p95,b.frameMs.p99,b.gaps.over33_3ms,b.gpuMs?.median,result.turns);
  assert(b.width===1440&&b.height===900&&b.elapsedMs>=Number(duration)&&!result.collisions);
  if(mode==='Walk')assert(result.turns>=Math.floor(Number(duration)/5500));
  assert.deepEqual(errors,[]);
  writes(variant+'-'+mode+'-'+round+'.json',{...metadata,variant,round,mode,info,...state,...result});
  await context.close();
}
try{
  if(!materialProbe)for(const v of run)await capture(v);
  for(let i=1;i<=Number(rounds);i++){
    for(const v of (i%2?[...run]:[...run].reverse())){
      for(const mode of (materialProbe?['D']:i%2?['D','Walk']:['Walk','D']))await measure(v,i,mode);
    }
  }
  assert.deepEqual(errors,[]);
}finally{await browser.close();server.httpServer.close()}
