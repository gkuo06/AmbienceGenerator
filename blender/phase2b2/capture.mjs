import {chromium} from '@playwright/test';
import fs from 'node:fs';
const dir='artifacts/phase2b2';
const browser=await chromium.launch({headless:true,channel:'chromium',args:['--use-angle=d3d11']});
try{
  const page=await browser.newPage({viewport:{width:1440,height:900},deviceScaleFactor:1,reducedMotion:'reduce'});
  await page.goto('http://127.0.0.1:4173/?test=1');
  await page.evaluate(()=>window.__cafe.assetsReady());
  if(await page.evaluate(()=>window.__cafe.asset().state)!=='authored')throw new Error('Authored asset did not load');
  const a=await page.evaluate(()=>window.__cafe.capture());
  fs.writeFileSync(dir+'/three-A-1440x900.png',Buffer.from(a.split(',')[1],'base64'));
  await page.locator('#explore').click();
  const route=await page.evaluate(()=>window.__world.walkRoute([[0,0,-2.35]]));
  if(!route.every(r=>r.reached))throw new Error('D approach failed');
  await page.keyboard.press('KeyE');
  await page.waitForFunction(()=>window.__cafe.stats().seat==='D'&&getComputedStyle(document.querySelector('#fade')).opacity==='0');
  const profiles=[];const before=await page.evaluate(()=>window.__cafe.currentCamera());
  for(const [width,height] of [[1440,900],[1920,1080],[2560,1080]]){
    const {png,...data}=await page.evaluate(([w,h])=>window.__world.reference(w,h),[width,height]);
    fs.writeFileSync(`${dir}/three-D-${width}x${height}.png`,Buffer.from(png.split(',')[1],'base64'));
    profiles.push({width,height,...data});
  }
  const after=await page.evaluate(()=>window.__cafe.currentCamera());
  if(JSON.stringify(before)!==JSON.stringify(after))throw new Error('Reference capture failed to restore the actual camera');
  fs.writeFileSync(dir+'/browser-profiles.json',JSON.stringify({profiles,cameraRestored:true},null,2)+'\n');
  console.log('Captured original camera framing at all three target resolutions.');
}finally{await browser.close();}
