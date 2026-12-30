import {chromium} from '@playwright/test';
import fs from 'node:fs';
import sharp from 'sharp';
const dir='artifacts/phase2b2/diagnostics';fs.mkdirSync(dir,{recursive:true});
const browser=await chromium.launch({headless:true,channel:'chromium',args:['--use-angle=d3d11']});
try{
 const page=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
 await page.goto('http://127.0.0.1:4173/?test=1');await page.evaluate(()=>window.__cafe.assetsReady());
 await page.locator('#explore').click();await page.evaluate(()=>window.__world.walkRoute([[0,0,-2.35]]));await page.keyboard.press('KeyE');
 await page.waitForFunction(()=>window.__cafe.stats().seat==='D');
 const layers=[];
 for(const [i,mode] of ['baseline','no-fire-shadow','no-contact-AO','no-normal-map'].entries()){
  const png=await page.evaluate(mode=>{
   const scene=window.__world.scene;
   scene.traverse(object=>{
    if(object.isPointLight&&Math.abs(object.position.z+5.60)<.001)object.castShadow=mode!=='no-fire-shadow';
   });
   scene.getObjectByName('Authored_Fireplace').traverse(object=>{
    if(!object.isMesh)return;const m=object.material;m.aoMapIntensity=mode==='no-contact-AO'?0:1;
    if(mode==='no-normal-map'){m.normalMap=null;m.needsUpdate=true;}
   });
   return window.__cafe.capture();
  },mode);
  const bytes=Buffer.from(png.split(',')[1],'base64');fs.writeFileSync(`${dir}/${mode}.png`,bytes);
  const crop=await sharp(bytes).extract({left:330,top:280,width:470,height:280}).png().toBuffer();
  layers.push({input:crop,left:(i%2)*470,top:Math.floor(i/2)*310+30});
  layers.push({input:Buffer.from(`<svg width="470" height="30"><text x="8" y="22" fill="white" font-size="18">${mode}</text></svg>`),left:(i%2)*470,top:Math.floor(i/2)*310});
 }
 await sharp({create:{width:940,height:620,channels:3,background:'#18221e'}}).composite(layers).png().toFile(dir+'/surface-comparison.png');
}finally{await browser.close();}
