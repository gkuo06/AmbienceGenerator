import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { compareFrames } from './frameComparison';

test('the production Camera D frame matches the isolated exporter and preserves collision geometry', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?test=1&fireplace=original');
  await page.locator('#explore').click();
  const route = await page.evaluate(() => (window as any).__world.walkRoute([[0, 0, -2.35]]));
  expect(route[0].reached).toBe(true);
  await page.keyboard.press('KeyE');
  await expect(page.locator('#seat-name')).toHaveText('By the fire');
  const capture = await page.evaluate(() => (window as any).__cafe.capture());
  await compareFrames(readFileSync('artifacts/phase2b1/three-D-1440x900.png'), Buffer.from(capture.split(',')[1], 'base64'));
  const colliders = await page.evaluate(() => (window as any).__world.colliders);
  expect(colliders).toEqual(JSON.parse(readFileSync('artifacts/phase1/reports/colliders.json', 'utf8')));
  expect(colliders).toHaveLength(79);
});
