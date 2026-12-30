import { chromium } from '@playwright/test';
import fs from 'node:fs';
const dir = 'artifacts/phase2b2';
fs.mkdirSync(dir, { recursive: true });
if (fs.existsSync(dir+'/original-cameras.json')) throw new Error('Original camera capture already exists; refusing to replace it.');
const browser = await chromium.launch({ headless: true, channel: 'chromium', args: ['--use-angle=d3d11'] });
try {
  const page = await browser.newPage({ viewport: {width:1440,height:900}, deviceScaleFactor:1, reducedMotion:'reduce' });
  await page.goto('http://127.0.0.1:4173/?test=1&fireplace=original');
  await page.waitForFunction(() => window.__cafe?.stats().draws > 5);
  const views = [];
  for (const id of ['A','D']) {
    if (id === 'D') {
      await page.locator('#explore').click();
      const route = await page.evaluate(() => window.__world.walkRoute([[0,0,-2.35]]));
      if (!route.every(p=>p.reached)) throw new Error('Hearth route did not reach D');
      await page.keyboard.press('KeyE');
      await page.waitForFunction(() => window.__cafe.stats().seat === 'D');
    }
    const data = await page.evaluate(() => ({camera:window.__cafe.currentCamera(),png:window.__cafe.capture(),state:window.__world.snapshot()}));
    views.push(data.camera);
    fs.writeFileSync(`${dir}/original-${id}-1440x900.png`,Buffer.from(data.png.split(',')[1],'base64'));
  }
  fs.writeFileSync(dir+'/original-cameras.json',JSON.stringify({source:'Production application, original procedural fireplace',views},null,2)+'\n');
  console.log('Preserved production Camera A and D captures and actual camera matrices.');
} finally { await browser.close(); }
