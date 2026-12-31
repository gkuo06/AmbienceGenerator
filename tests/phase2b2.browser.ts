import { test, expect, type Page } from '@playwright/test';
import fs from 'node:fs';
import { compareFrames } from './frameComparison';

const dir=process.env.CAFE_TEST_OUTPUT ? process.env.CAFE_TEST_OUTPUT+'/phase2b2' : 'artifacts/phase2b2';
fs.mkdirSync(dir,{recursive:true});
const original=JSON.parse(fs.readFileSync('artifacts/phase2b2/original-cameras.json','utf8')).views;
const baseline=JSON.parse(fs.readFileSync('artifacts/phase2b1/three-landmarks-1440x900.json','utf8'));
async function enter(page: Page, query='') {
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.goto('/?test=1'+query);
  await page.evaluate(()=>(window as any).__cafe.assetsReady());
}
async function sit(page: Page) {
  await page.locator('#explore').click();
  const route=await page.evaluate(()=>(window as any).__world.walkRoute([[0,0,-2.35]]));
  expect(route.every((r:{reached:boolean})=>r.reached)).toBe(true);
  await page.keyboard.press('KeyE');
  await expect(page.locator('#seat-name')).toHaveText('By the fire');
  await expect(page.locator('#fade')).toHaveCSS('opacity','0');
}
async function capture(page: Page,name: string) {
  const png=await page.evaluate(()=>(window as any).__cafe.capture());
  const bytes=Buffer.from(png.split(',')[1],'base64');fs.writeFileSync(dir+'/'+name+'.png',bytes);return bytes;
}

test('authored fireplace round trip preserves D, landmarks, collisions and suspend/resume/stand',async({page})=>{
  const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
  await enter(page);
  const asset=await page.evaluate(()=>(window as any).__cafe.asset());
  expect(asset.state).toBe('authored');expect(asset.removedOriginalMeshes).toBe(26);
  expect(asset.metrics.materials).toBe(11);expect(asset.metrics.triangles).toBe(25798);
  await capture(page,'three-A-1440x900');
  await sit(page);
  const evidence=await page.evaluate(()=>({camera:(window as any).__cafe.currentCamera(),
    scene:(window as any).__world.fireplace(),state:(window as any).__world.snapshot(),colliders:(window as any).__world.colliders}));
  const camera=original.find((v:{id:string})=>v.id==='D');
  for(const key of ['worldMatrix','projectionMatrix','position','quaternion','verticalFov','aspect','near','far'])expect(evidence.camera[key]).toEqual(camera[key]);
  expect(evidence.scene.originalVisible).toBe(1);
  expect(evidence.colliders).toEqual(JSON.parse(fs.readFileSync('artifacts/phase1/reports/colliders.json','utf8')));
  const pixels=[[573,87],[441,691],[785,583],[896,618]];
  for(const [i,point] of evidence.scene.landmarks.entries()){
    expect(Math.hypot(point.pixel[0]-pixels[i][0],point.pixel[1]-pixels[i][1])).toBeLessThan(2);
    const exact=(Array.isArray(baseline)?baseline:baseline.points).find((p:{name:string})=>p.name===point.name);
    expect(Math.hypot(point.pixel[0]-exact.pixel[0],point.pixel[1]-exact.pixel[1])).toBeLessThan(.001);
  }
  await capture(page,'three-D-1440x900');
  await page.evaluate(()=>(window as any).__cafe.suspend());
  const frozen=await page.evaluate(()=>(window as any).__cafe.stats());
  await page.waitForTimeout(350);
  expect(await page.evaluate(()=>(window as any).__cafe.stats())).toMatchObject({active:false,draws:frozen.draws,simulationTime:frozen.simulationTime});
  await page.evaluate(()=>(window as any).__cafe.resume());
  await expect.poll(()=>page.evaluate(()=>(window as any).__cafe.stats().draws)).toBeGreaterThan(frozen.draws);
  const after=await capture(page,'three-D-after-resume');
  await compareFrames(fs.readFileSync(dir+'/three-D-1440x900.png'),after);
  await page.locator('#stand').click();
  await expect(page.locator('body')).toHaveAttribute('data-mode','walking');
  const standing=await page.evaluate(()=>(window as any).__world.snapshot());
  expect(standing.colliding).toBeNull();expect(standing.seat).toBeNull();
  fs.writeFileSync(dir+'/browser-verification.json',JSON.stringify({asset,...evidence,suspend:frozen,standing,errors},null,2)+'\n');
  expect(errors).toEqual([]);
});

test('missing authored GLB restores the exact original visible fireplace',async({page})=>{
  await page.route('**/assets/fireplace/fireplace-v1.glb',route=>route.fulfill({status:404,body:'Missing test asset'}));
  await enter(page);await sit(page);
  expect(await page.evaluate(()=>(window as any).__cafe.asset())).toMatchObject({state:'fallback',removedOriginalMeshes:0});
  expect(await page.evaluate(()=>(window as any).__world.fireplace().originalVisible)).toBe(27);
  await compareFrames(fs.readFileSync('artifacts/phase2b2/original-D-1440x900.png'),await capture(page,'three-D-fallback'));
});

test('authored GLB PBR channels and cached resources survive instance release and dispose once',async({page})=>{
  await enter(page);
  const result=await page.evaluate(async()=>{
    const assets=(window as any).__world.assets;
    const root=await assets.loadModel('/assets/fireplace/fireplace-v1.glb');
    const resources=new Set<any>();const maps:any[]=[];
    root.traverse((object:any)=>{
      if(!object.isMesh)return;resources.add(object.geometry);
      for(const material of Array.isArray(object.material)?object.material:[object.material]){
        resources.add(material);
        maps.push({color:material.map?.colorSpace,normal:material.normalMap?.colorSpace,rough:material.roughnessMap?.colorSpace,
          ao:material.aoMap?.channel,vertexColors:material.vertexColors,uvs:!!object.geometry.attributes.uv1});
        for(const value of Object.values(material))if((value as any)?.isTexture)resources.add(value);
      }
    });
    const counts=new Map<any,number>();for(const resource of resources){counts.set(resource,0);resource.addEventListener('dispose',()=>counts.set(resource,counts.get(resource)!+1));}
    assets.release(root);const early=[...counts.values()].reduce((a,b)=>a+b,0);
    assets.dispose();assets.dispose();
    return {maps,early,counts:[...counts.values()]};
  });
  expect(result.early).toBe(0);expect(result.counts.length).toBeGreaterThan(40);
  expect(result.counts.every((n:number)=>n===1)).toBe(true);
  expect(result.maps).toHaveLength(11);
  for(const material of result.maps)expect(material).toEqual({color:'srgb',normal:'',rough:'',ao:1,vertexColors:true,uvs:true});
});
