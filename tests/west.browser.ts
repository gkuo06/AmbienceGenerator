import {test,expect,type Page} from '@playwright/test';

const base='/?test=1&hearth=progressive&quality=balanced';
const url=base+'&counter=west';

async function load(page:Page,where=url){
  await page.goto(where,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>(window as any).__world?.runtime().complete);
  return page.evaluate(()=>{
    const w=(window as any).__world;
    let old=0;
    w.scene.traverseVisible((m:any)=>{
      old+=m.userData.sourceCollections?.filter((k:string)=>k==='WestOriginal').length??0;
    });
    return {old,west:w.hearth().west,state:w.runtime(),colliders:w.colliders,
      files:performance.getEntriesByType('resource').map(e=>new URL(e.name).pathname)
        .filter(p=>/^\/assets\/west[/-]/.test(p))};
  });
}

test('only opt-in Progressive asks for west, and the bar remains solid from the aisle',async({page})=>{
  const original=await load(page,base);
  expect(original.files).toEqual([]);
  for(const mode of ['original','fireside']){
    await page.goto('/?test=1&counter=west&hearth='+mode);
    await page.evaluate(()=>(window as any).__cafe.assetsReady());
    expect(await page.evaluate(()=>performance.getEntriesByType('resource')
      .some(e=>e.name.includes('/assets/west')))).toBe(false);
  }
  const now=await load(page);
  expect(now.colliders).toEqual(original.colliders);
  expect(now.old).toBe(0);
  expect(now.west.removed).toBe(20);
  expect(now.files.length).toBe(new Set(now.files).size);
  expect(Object.values<number>(now.west.triangles).reduce((n,x)=>n+x,0)).toBeLessThanOrEqual(25000);
  expect(Object.values<any>(now.state.jobs).filter(r=>r.zone==='espresso')).toHaveLength(5);
  await page.locator('#explore').click();
  await page.waitForFunction(()=>(window as any).__world.snapshot().mode==='walking');
  const result=await page.evaluate(()=>{
    const w=(window as any).__world;
    return {route:w.walkRoute([[0,0,1.15],[-3.41,0,1.15],[-3.41,0,-.715],[-4.19,0,-.715],[-5.05,0,-.715]]),
      end:w.snapshot()};
  });
  expect(result.route.map((s:any)=>s.reached)).toEqual([true,true,true,true,false]);
  expect(result.end.colliding).toBeNull();
  expect(result.end.position[0]).toBeGreaterThanOrEqual(-4.316);
});

test('essential scan failure keeps all placeholders, optional damage falls back per map',async({page})=>{
  await page.route('**/west/v1/beurre.glb',route=>route.abort());
  const absent=await load(page);
  expect(absent.old).toBe(20);
  expect(absent.state.stage).toBe('fallback');
  expect(absent.files.some((file:string)=>file.endsWith('.ktx2'))).toBe(false);
  await expect(page.locator('#explore')).toBeEnabled();
  await page.unroute('**/west/v1/beurre.glb');
  await page.route('**/west/v1/fond.ktx2',r=>r.fulfill({body:'damaged'}));
  await page.route('**/west/v1/grain.*',r=>r.abort());
  const damaged=await load(page);
  expect(damaged.state.finishes).toMatchObject({fond:'webp',grain:'compact'});
  expect(damaged.old).toBe(0);
  expect(damaged.state.stage).toBe('fallback');
  await expect(page.locator('#explore')).toBeEnabled();
});

test('compact to full has no rebuild, exactly one material owner and no retained entry samplers',async({page})=>{
  let resume!:()=>void;
  const hold=new Promise<void>(resolve=>resume=resolve);
  await page.route(/\/west\/v1\/(fond|grain)\.(ktx2|webp)$/,async route=>{await hold;await route.continue()});
  await page.goto(url,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>(window as any).__world?.runtime().interactive);
  const shape=()=>page.evaluate(()=>{
    const w=(window as any).__world;
    const parts=w.scene.getObjectByName('West counter').children;
    const shared=parts.filter((m:any)=>m.material.map);
    const mat=shared[0].material;
    return {slots:shared.length,shared:new Set(shared.map((m:any)=>m.material)).size,
      shape:parts.map((m:any)=>m.geometry.uuid),map:mat.map.uuid,micro:mat.alphaMap.uuid,
      compact:[...w.assets.sources.keys()].filter((p:string)=>p.includes('west/v1/entry-')).length};
  });
  const before=await shape();
  resume();
  expect(before).toMatchObject({compact:2,slots:3,shared:1});
  await page.waitForFunction(()=>(window as any).__world.runtime().complete);
  const after=await shape();
  expect(after).toMatchObject({shape:before.shape,compact:0,slots:3,shared:1});
  expect(after.map).not.toBe(before.map);
  expect(after.micro).not.toBe(before.micro);
  for(let i=0;i<3;i++){
    if(i>0){
      const again=await load(page,base+'&counter=webp');
      expect(again.state.finishes).toMatchObject({fond:'webp',grain:'webp'});
      expect(again.files.some((p:string)=>p.endsWith('.ktx2'))).toBe(false);
    }
    const result=await page.evaluate(()=>{
      const w=(window as any).__world,objects=new Set<any>();
      for(const m of w.scene.getObjectByName('West counter').children){
        for(const a of [m.geometry,m.material,m.material.map,m.material.alphaMap])if(a)objects.add(a);
      }
      const hits=new Map<any,number>();
      for(const o of objects)o.addEventListener('dispose',()=>hits.set(o,(hits.get(o)??0)+1));
      for(let j=0;j<2;j++)window.dispatchEvent(new PageTransitionEvent('pagehide'));
      return {count:objects.size,disposed:hits.size,once:[...hits.values()].every(n=>n===1),remaining:w.scene.children.length};
    });
    expect(result).toEqual({count:10,disposed:10,once:true,remaining:0});
  }
});
