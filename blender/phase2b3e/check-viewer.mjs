/** Independent functional check. Headless results are never used for GPU claims. */
import {chromium} from '@playwright/test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const here='artifacts/phase2b3e/';
const read=p=>JSON.parse(fs.readFileSync(here+p,'utf8'));
const baseline=read('baseline/B-capture.json');
const profiles=['baseline/A','baseline/B','structure/C','lighting/C','detail/C','review/C','release/C','static/D'];
const chromiumApp=await chromium.launch({headless:true,channel:'chromium'});
try{
  const page=await chromiumApp.newPage({viewport:{width:1560,height:1080}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(process.argv[2]??pathToFileURL(here+'compare.html').href);
  const views=await page.locator('#pose option').evaluateAll(opts=>opts.map(o=>o.value));
  assert.equal(views.length,12);
  const images=new Set();
  for(const prefix of profiles){
    const data=read(prefix+'-capture.json');
    assert.deepEqual(data.colliders,baseline.colliders);
    for(const [name,ref] of Object.entries(baseline.views)){
      assert.deepEqual(data.views[name].camera.worldMatrix,ref.camera.worldMatrix,name+' '+prefix);
      assert.deepEqual(data.views[name].camera.projectionMatrix,ref.camera.projectionMatrix);
    }
  }
  for(const view of views){
    await page.selectOption('#pose',view);
    for(const edition of 'ABCDXYPQRS'){
      await page.selectOption('#left',edition);
      const src=await page.locator('#leftImg').evaluate(async img=>{await img.decode();return [img.src,img.naturalWidth,img.naturalHeight]});
      assert.deepEqual(src.slice(1),[1440,900]);images.add(src[0]);
      if(edition==='X'||edition==='Y'){
        const url=decodeURIComponent(new URL(src[0]).pathname);
        const folder=url.replace(/^.*\/artifacts\//,'/').slice(1,url.replace(/^.*\/artifacts\//,'/').lastIndexOf('/'));
        const ref=read('../'+folder+'/renders.json').cameras[view];
        const camera=baseline.views[view].camera;
        const m=camera.worldMatrix;
        const world=[0,2,1,3].map((row,j)=>[0,1,2,3].map(i=>m[row+4*i]*(j===1?-1:1)));
        const delta=Math.max(...world.flat().map((v,i)=>Math.abs(v-ref.matrix.flat()[i])));
        assert(delta<1e-6 && Math.abs(camera.projectionMatrix[5]*12-ref.lens)<1e-5,view+' '+delta);
      }
    }
  }
  assert.equal(images.size,120);
  await page.click('#before');await page.click('#swap');
  assert.equal(await page.inputValue('#left'),'C');
  await page.locator('#position').press('ArrowRight');
  assert.equal(await page.locator('#view').evaluate(e=>e.style.getPropertyValue('--split')),'51%');
  await page.click('#zoom');
  assert.equal(await page.locator('#view').evaluate(e=>e.clientWidth),1440);
  await page.click('#offline');
  assert.equal(await page.inputValue('#right'),'Y');
  await page.click('#allRight');
  assert(await page.locator('#divider').isHidden());
  await page.locator('summary').click();
  await page.locator('#frames img').last().scrollIntoViewIfNeeded();
  await page.locator('#frames img').evaluateAll(items=>Promise.all(items.map(async i=>{i.loading='eager';await i.decode()})));
  assert.equal(await page.locator('#frames img').count(),16);
  for(const name of ['C-D','C-D2']){
    const url=new URL('wide/'+name+'.png',page.url()).href;
    const dims=await page.evaluate(async src=>{const img=new Image();img.src=src;await img.decode();return [img.width,img.height]},url);
    assert.deepEqual(dims,[1920,1080]);
  }
  await page.setViewportSize({width:390,height:812});await page.click('#zoom');
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(errors,[]);
  console.log('120 images verified, 16 motion frames, two widescreen shots, 18 matched browser poses, 12 Cycles projections per edition, swap, slider, native pixels and mobile width.');
} finally {await chromiumApp.close()}
