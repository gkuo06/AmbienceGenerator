import { chromium } from '@playwright/test';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
import { readFileSync } from 'node:fs';
const read = stem => JSON.parse(readFileSync('artifacts/phase2b3d1/'+stem+'-capture.json','utf8')).views;
const expected = read('baseline/C');
const browser=await chromium.launch({headless:true,channel:'chromium'});
try {
  const page=await browser.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(pathToFileURL(path.resolve('artifacts/phase2b3d1/compare.html')).href);
  const paths=new Set();
  for(const pose of ['A','D','F','Walk','Foot','Shelf','Detail','Bay','Cloth','Fen']){
    await page.selectOption('#pose',pose);
    for (const select of ['baseline/A','baseline/B','baseline/C','final/D','chair-check/H','final/E','visual/E','reference/Cycles']){
      if(select!=='reference/Cycles'){
        const {camera}=read(select)[pose];
        assert.deepEqual(camera.worldMatrix,expected[pose].camera.worldMatrix,select+' '+pose);
        assert.deepEqual(camera.projectionMatrix,expected[pose].camera.projectionMatrix,select+' '+pose);
      }
      await page.selectOption('#one',select);
      const img=await page.locator('#left').evaluate(async el=>{await el.decode();return [el.src,el.naturalWidth,el.naturalHeight]});
      assert.equal(img[1],1440);assert.equal(img[2],900);paths.add(img[0]);
    }
  }
  await page.locator('#swap').click();
  assert.equal(await page.locator('#one').inputValue(),'final/E');
  await page.locator('#divide').press('ArrowRight');
  assert.equal(await page.locator('#view').evaluate(el=>el.style.getPropertyValue('--cut')),'51%');
  assert.equal(paths.size,80);assert.deepEqual(errors,[]);
  console.log('Divider, swap, and 80 1440 x 900 PNGs verified.');
} finally {
  await browser.close();
}
