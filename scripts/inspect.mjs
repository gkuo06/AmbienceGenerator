import { chromium } from '@playwright/test';
import fs from 'node:fs';

const phase1 = 'artifacts/phase1';
console.log('Launching isolated render check');
const browser = await chromium.launch({ headless: true, channel: 'chromium', args: ['--use-angle=d3d11'] });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
page.on('console', message => { if (message.type() === 'error' || message.type() === 'warning') console.log(message.type(), message.text()); });
page.on('pageerror', error => console.log('PAGE ERROR', error.message));
await page.goto('http://127.0.0.1:4173/?test=1', { timeout: 60000 });
await page.waitForTimeout(10000);
console.log(await page.evaluate(() => ({ ready: Boolean(window.__world), error: document.querySelector('#error-message').textContent, body: document.body.dataset.mode })));
await page.screenshot({ path: `${phase1}/images/inspection.png`, timeout: 60000 });
if (await page.evaluate(() => Boolean(window.__world))) {
  const metrics = await page.evaluate(() => window.__world.snapshot());
  console.log(metrics);
  fs.mkdirSync(`${phase1}/reports`, { recursive: true });
  fs.writeFileSync(`${phase1}/reports/performance.json`, JSON.stringify({ viewport: { width: 1440, height: 900 }, warmupSeconds: 10, metrics }, null, 2));
  fs.writeFileSync(`${phase1}/reports/colliders.json`, JSON.stringify(await page.evaluate(() => window.__world.colliders), null, 2));
}
await browser.close();
