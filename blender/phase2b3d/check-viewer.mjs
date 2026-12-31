import { chromium } from '@playwright/test';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
const browser=await chromium.launch({headless:true,channel:'chromium'});
try {
  const page=await browser.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(pathToFileURL(path.resolve('artifacts/phase2b3d/compare.html')).href);
  const paths=new Set();
  for(const pose of ['A','Walk','D','Shelf','Detail']){
    await page.selectOption('#pose',pose);
    if(pose==='Shelf')assert.equal(await page.inputValue('#one'),'shelf-before/C');
    for (const select of await page.locator('#one option').evaluateAll(list=>list.map(el=>el.value))){
      await page.selectOption('#one',select);
      const img=await page.locator('#left').evaluate(async el=>{await el.decode();return [el.src,el.naturalWidth,el.naturalHeight]});
      assert.equal(img[1],1440);assert.equal(img[2],900);paths.add(img[0]);
    }
  }
  await page.locator('#swap').click();
  assert.equal(await page.locator('#one').inputValue(),'v2/C');
  await page.locator('#divide').press('ArrowRight');
  assert.equal(await page.locator('#view').evaluate(el=>el.style.getPropertyValue('--cut')),'51%');
  assert.equal(paths.size,24);assert.deepEqual(errors,[]);
  console.log('Divider, swap, and 24 matched 1440 x 900 PNGs verified.');
} finally {
  await browser.close();
}
