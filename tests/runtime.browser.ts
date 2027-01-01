import { test, expect, type Page } from '@playwright/test';

const path = '/?test=1&hearth=progressive';
const runtime = (page:Page) => page.evaluate(()=>(window as any).__world.runtime());
async function ready(page:Page,query='') {
  await page.goto(path+query,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>(window as any).__world?.runtime().complete);
  return runtime(page);
}

test('delivery order, occupied gate, shared promotion, disposal and stable preferences',async ({page})=>{
  let unblock!:()=>void;
  const gate=new Promise<void>(r=>unblock=r);
  await page.route('**/pair.glb',async route=>{await gate;await route.continue();});
  await page.addInitScript(()=>localStorage.setItem('lhiver-runtime-v1','{bad'));
  await page.goto(path,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>!!(window as any).__world);
  await expect(page.locator('#explore')).toBeDisabled();
  await page.locator('canvas').dispatchEvent('click');
  expect(await page.locator('body').getAttribute('data-mode')).toEqual('welcome');
  expect(await page.locator('#quality').inputValue()).toBe('auto');
  unblock();
  await page.waitForFunction(()=>(window as any).__world.runtime().complete);
  const result=await page.evaluate(()=>{
    const w=(window as any).__world;
    const parts=['Fen','Fauteuil','Rayon','Est'].map(id=>w.scene.getObjectByName(id).material);
    const timings=Object.fromEntries(performance.getEntriesByType('mark').map(m=>[m.name,m.startTime]));
    const urls=performance.getEntriesByType('resource').filter(s=>s.name.startsWith(location.origin+'/assets/'));
    return {timings, shared:new Set(parts.map(m=>m.map)).size,
      noDuplicates:new Set(urls.map(s=>s.name)).size===urls.length,
      noCompact:parts.every(m=>!m.map.userData.sourceURL.includes('phase2b3f')),
      compactRetired:!Array.from(w.assets.sources.keys() as Iterable<string>).some(k=>k.includes('phase2b3f'))};
  });
  const t = result.timings;
  for(const [a,b] of [['architecture','architectureReady'],['nearby','shaders'],['shadersReady','firstDraw'],
    ['firstDraw','interactive'],['interactive','basis'],['basis','resources'],['resources','complete']])
    expect(t['cafe:'+a]).toBeLessThanOrEqual(t['cafe:'+b]);
  expect(result).toMatchObject({shared:1,noDuplicates:true,noCompact:true,compactRetired:true});
  const teardown=await page.evaluate(()=>{
    const w=(window as any).__world;
    const objects=new Set<any>();
    w.scene.traverse((m:any)=>{
      if(m.geometry)objects.add(m.geometry);
      if(m.material)for(const item of [m.material].flat()){
        objects.add(item);
        for(const v of Object.values(item) as any[])if(v?.isTexture)objects.add(v);
      }
    });
    const disposed=new Map<any,number>();
    objects.forEach(obj=>obj.addEventListener('dispose',()=>disposed.set(obj,(disposed.get(obj)||0)+1)));
    const tracked=w.scene.getObjectByName('Fen').material.map;
    window.dispatchEvent(new PageTransitionEvent('pagehide'));
    window.dispatchEvent(new PageTransitionEvent('pagehide'));
    return {calls:disposed.get(tracked),remaining:w.scene.children.length,active:!!(window as any).__cafe,
      undisposed:objects.size-disposed.size,dupes:[...disposed.values()].filter(n=>n>1).length};
  });
  expect(teardown).toEqual({calls:1,remaining:0,active:false,undisposed:0,dupes:0});
});

test('preference persistence, invalid query, resizing and graphics recovery',async ({page})=>{
  await ready(page,'&quality=balanced');
  await page.locator('#settings-open').click();
  await page.locator('#quality').selectOption('auto');
  await page.locator('#limit').selectOption('low');
  await page.locator('#rate').selectOption('24');
  await page.locator('#settings-dialog .close-action').click();
  const state=await ready(page,'&quality=unknown&rate=0');
  expect(state).toMatchObject({rate:24,limit:'low',stage:'ready'});
  for(const [width,height] of [[1366,768],[1536,864],[2560,1440],[2100,900],[1440,900]]){
    await page.setViewportSize({width,height});
    await page.waitForFunction(({width,height})=>{
      const c=document.querySelector('canvas')!;
      return c.width*c.height<=921600 && Math.abs(c.width/c.height-width/height)<.004 &&
        Math.abs(c.width-Math.floor(width*Math.sqrt(921600/(width*height))))<=1;
    },{width,height});
  }
  const possible=await page.evaluate(()=>{
    const ext=document.querySelector('canvas')!.getContext('webgl2')!.getExtension('WEBGL_lose_context');
    if(!ext)return false;
    (window as any).loss=ext;
    ext.loseContext();return true;
  });
  test.skip(!possible,'WEBGL_lose_context unavailable');
  await expect(page.locator('#error-panel')).toBeVisible();
  await page.evaluate(()=>(window as any).loss.restoreContext());
  await page.waitForFunction(()=>!(window as any).__world.runtime().lost && (window as any).__cafe.stats().calls>80);
  await expect(page.locator('#error-panel')).toBeHidden();
  expect((await runtime(page)).stage).toBe('ready');
});

test('corrupt KTX2, optional images missing in both formats and failed lightmap',async ({page})=>{
  await page.route('**/merino.ktx2',route=>route.fulfill({body:'invalid'}));
  await page.route('**/phase2b3d1/v1/normal.*',route=>route.abort());
  const state=await ready(page);
  if(state.finishes.salon==='ktx2')expect(state.finishes.merino).toBe('webp');
  expect(state.finishes.normal).toBe('compact');
  expect(state.stage).toBe('fallback');
  await expect(page.locator('#explore')).toBeEnabled();
  await page.route('**/lighting/indirect.png',route=>route.abort());
  const fallback=await ready(page);
  expect(fallback.stage).toBe('fallback');
  await page.locator('#explore').click();
  await expect(page.locator('body')).toHaveAttribute('data-mode','walking');
});

test('absent compression, essential failure, retry and safe cancellation',async ({page})=>{
  await page.addInitScript(()=>{
    const proto=WebGL2RenderingContext.prototype;
    const old=proto.getExtension;
    proto.getExtension=function(this:WebGL2RenderingContext,name:string) {
      return name.includes('compress') ? null : Reflect.apply(old,this,[name]);
    } as typeof old;
  });
  let attempts=0;
  await page.route('**/fireplace-v1.glb',route=>{attempts++;return route.abort();});
  expect((await ready(page)).stage).toBe('fallback');
  expect(attempts).toBe(2);
  await expect(page.locator('#explore')).toBeEnabled();
  await page.unroute('**/fireplace-v1.glb');
  await page.route('**/pair.glb',async route=>{await new Promise(r=>setTimeout(r,600));await route.continue().catch(()=>{});});
  await page.goto(path,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>!!(window as any).__world);
  await page.goto('about:blank');
  const result=await ready(page);
  expect(Object.values(result.finishes)).toEqual(Array(5).fill('webp'));
  expect(await page.evaluate(()=>performance.getEntriesByType('resource').some(e=>/ktx2|basis_transcoder/.test(e.name)))).toBe(false);
});

test('shader preparation holds entry and the original fallback downloads no progressive assets',async ({page})=>{
  await page.addInitScript(()=>{
    const p=WebGL2RenderingContext.prototype;
    const original=p.getProgramParameter;
    p.getProgramParameter=function(this:WebGL2RenderingContext,program:WebGLProgram,name:number) {
      if(name===0x91b1 && (window as any).stall)return false;
      return original.call(this,program,name);
    };
    (window as any).stall=true;
  });
  await page.goto(path,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>performance.getEntriesByName('cafe:shaders').length>0);
  if(await page.evaluate(()=>!!document.querySelector('canvas')!.getContext('webgl2')!.getExtension('KHR_parallel_shader_compile')))
    await expect(page.locator('#explore')).toBeDisabled();
  await page.evaluate(()=>{ (window as any).stall=false; });
  await expect(page.locator('#explore')).toBeEnabled({timeout:60000});
  await page.goto('/?test=1');
  await page.evaluate(()=>(window as any).__cafe.assetsReady());
  expect(await page.evaluate(()=>performance.getEntriesByType('resource').some(e=>e.name.includes('phase2b3f')))).toBe(false);
});
