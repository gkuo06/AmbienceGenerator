import {chromium} from '@playwright/test';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true,channel:'chromium',args:['--use-angle=d3d11']});
try{
 const page=await browser.newPage({viewport:{width:1440,height:900},deviceScaleFactor:1,reducedMotion:'no-preference'});
 await page.goto('http://127.0.0.1:4173/?test=1');await page.evaluate(()=>window.__cafe.assetsReady());
 await page.locator('#explore').click();
 assert((await page.evaluate(()=>window.__world.walkRoute([[0,0,-2.35]]))).every(p=>p.reached));
 const cycles=[];
 for(let i=0;i<5;i++){
  await page.keyboard.press('KeyE');
  await page.waitForFunction(()=>window.__cafe.stats().seat==='D'&&getComputedStyle(document.querySelector('#fade')).opacity==='0');
  const before=await page.evaluate(()=>({stats:window.__cafe.stats(),camera:window.__cafe.currentCamera()}));
  await page.evaluate(()=>window.__cafe.suspend());
  const frozen=await page.evaluate(()=>window.__cafe.stats());await page.waitForTimeout(300);
  const held=await page.evaluate(()=>window.__cafe.stats());
  assert.equal(held.draws,frozen.draws);assert.equal(held.simulationTime,frozen.simulationTime);
  const first=await page.evaluate(frozen=>new Promise(resolve=>{
   window.__cafe.resume();
   const sample=()=>{const stats=window.__cafe.stats();if(stats.draws>frozen.draws)resolve(stats);else requestAnimationFrame(sample);};
   requestAnimationFrame(sample);
  }),frozen);
  assert.equal(first.simulationTime,frozen.simulationTime);
  assert.deepEqual(await page.evaluate(()=>window.__cafe.currentCamera()),before.camera);
  await page.locator('#stand').click();await page.waitForFunction(()=>window.__world.snapshot().mode==='walking');
  const standing=await page.evaluate(()=>window.__world.snapshot());assert.equal(standing.colliding,null);assert.equal(standing.active,true);
  cycles.push({cycle:i+1,before:before.stats,frozen,held,firstResumedFrame:first,standing});
 }
 const resources=cycles.map(r=>[r.before.geometries,r.before.textures]);
 assert(resources.every(r=>JSON.stringify(r)===JSON.stringify(resources[0])));
 fs.writeFileSync('artifacts/phase2b2/recovery-five-cycles.json',JSON.stringify({pass:true,motionEnabled:true,cycles,stableResidentResources:resources[0]},null,2)+'\n');
 console.log('Five D sit/suspend/resume/stand cycles passed; first resumed simulation delta zero; resources stable.');
}finally{await browser.close();}
