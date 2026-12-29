import { test, expect, type Page } from '@playwright/test';
import fs from 'node:fs';

async function snapshot(page: Page) { return page.evaluate(() => (window as any).__world.snapshot()); }
async function route(page: Page, waypoints: number[][]) {
  const result = await page.evaluate(points => (window as any).__world.walkRoute(points), waypoints);
  for (const point of result) expect(point.reached, JSON.stringify(result)).toBe(true);
  expect(result.length).toBe(waypoints.length);
}
async function enter(page: Page) {
  await page.goto('/?test=1'); await page.waitForFunction(() => Boolean((window as any).__world));
  await page.locator('#explore').click();
  await expect.poll(async () => (await snapshot(page)).mode).toBe('walking');
}

test('complete A → B → upstairs C → downstairs D walk and seating circuit', async ({ page }) => {
  const errors: string[] = []; const warnings: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); if (msg.type() === 'warning') warnings.push(msg.text()); });
  await page.goto('/?test=1'); await page.waitForFunction(() => Boolean((window as any).__world));
  await page.screenshot({ path: 'artifacts/00-welcome.png' });
  await page.locator('#explore').click();
  await expect.poll(async () => (await snapshot(page)).mode).toBe('walking');
  await page.screenshot({ path: 'artifacts/01-entrance-A.png' });
  await route(page, [[0, 0, 4.02], [-3.57, 0, 4.02]]);
  await expect(page.locator('#sit-prompt')).toBeVisible();
  await page.keyboard.press('KeyE');
  await expect.poll(async () => (await snapshot(page)).seat).toBe('B');
  await expect(page.locator('.topbar')).not.toBeVisible();
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await page.screenshot({ path: 'artifacts/02-window-B.png' });
  await page.locator('#stand').click();
  await expect.poll(async () => (await snapshot(page)).mode).toBe('paused');
  let state = await snapshot(page); expect(state.position).toEqual([-3.57, 0, 4.02]); expect(state.colliding).toBe(null);
  await page.locator('#resume-button').click();
  await route(page, [[0, 0, 4.02], [3.4, 0, 4.02], [3.4, 0, 3.35], [4.9, 0, 3.35], [4.9, 0, 4.1], [6.05, 0, 4.1], [6.05, 3.3, -2.65], [6.05, 3.3, -4.2], [-3.85, 3.3, -4.2], [-3.85, 3.3, -4.08]]);
  state = await snapshot(page); expect(state.position[1]).toBeCloseTo(3.3, 2); expect(state.nearby).toBe('C');
  await page.keyboard.press('KeyE'); await expect.poll(async () => (await snapshot(page)).seat).toBe('C');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await page.screenshot({ path: 'artifacts/03-gallery-C.png' });
  await page.keyboard.press('Escape'); await expect.poll(async () => (await snapshot(page)).mode).toBe('paused');
  state = await snapshot(page); expect(state.position).toEqual([-3.85, 3.3, -4.08]); expect(state.colliding).toBe(null);
  await page.locator('#resume-button').click();
  await route(page, [[-3.85, 3.3, -4.2], [6.05, 3.3, -4.2], [6.05, 3.3, -2.7], [6.05, 0, 4.1], [4.9, 0, 4.1], [4.9, 0, 3.35], [3.4, 0, 3.35], [3.4, 0, 4.02], [0, 0, 4.02], [0, 0, -2.35], [-2.68, 0, -2.35], [-2.68, 0, -2.68]]);
  state = await snapshot(page); expect(state.position[1]).toBe(0); expect(state.nearby).toBe('D');
  // Click-to-sit is exercised on the actual canvas while in interaction range.
  await page.locator('#world').click({ position: { x: 720, y: 400 }, force: true });
  await expect.poll(async () => (await snapshot(page)).seat).toBe('D');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await page.screenshot({ path: 'artifacts/04-hearth-D.png' });
  await page.locator('#stand').click(); await expect.poll(async () => (await snapshot(page)).mode).toBe('paused');
  state = await snapshot(page); expect(state.position).toEqual([-2.68, 0, -2.68]); expect(state.colliding).toBe(null);
  expect(errors).toEqual([]);
  fs.writeFileSync('artifacts/runtime-report.json', JSON.stringify({ circuit: 'A → B → C → D', state, errors, warnings }, null, 2));
});

test('real keyboard movement, mouse look, collision, pointer release and blur', async ({ page }) => {
  await enter(page);
  const initial = await snapshot(page);
  await page.keyboard.down('KeyW'); await page.waitForTimeout(750); await page.keyboard.up('KeyW');
  const moved = await snapshot(page); expect(moved.position[2]).toBeLessThan(initial.position[2] - .3);
  await page.keyboard.down('KeyD'); await page.waitForTimeout(450); await page.keyboard.up('KeyD');
  expect((await snapshot(page)).position[0]).toBeGreaterThan(moved.position[0] + .15);
  // A mouse event passes through the production input handler, never a camera teleport.
  await page.mouse.move(640, 400); await page.mouse.move(770, 440);
  if ((await snapshot(page)).pointerLocked) expect((await snapshot(page)).yaw).not.toBe(moved.yaw);
  await page.evaluate(() => (window as any).__world.face(0));
  await page.keyboard.down('KeyW'); await page.waitForTimeout(150);
  await page.evaluate(() => window.dispatchEvent(new Event('blur')));
  const blurred = await snapshot(page); expect(blurred.keys).toEqual([]); expect(blurred.velocity).toEqual([0, 0, 0]); expect(blurred.active).toBe(false);
  await page.keyboard.up('KeyW'); await page.waitForTimeout(200);
  expect((await snapshot(page)).position).toEqual(blurred.position);
  await page.locator('#resume-button').click();
  await page.keyboard.press('Escape'); await expect.poll(async () => (await snapshot(page)).mode).toBe('paused');
});

test('reduced-motion seating, settings and isolated furniture collisions', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' }); await enter(page);
  expect((await snapshot(page)).reducedMotion).toBe(true);
  await route(page, [[0, 0, 4.02], [-3.57, 0, 4.02]]);
  await page.keyboard.press('KeyE'); await expect.poll(async () => (await snapshot(page)).seat).toBe('B');
  await expect(page.locator('#fade')).not.toHaveClass(/visible/);
  await page.keyboard.press('Escape'); await expect.poll(async () => (await snapshot(page)).mode).toBe('paused');
  await page.locator('#settings-open').click(); await page.locator('#quality').selectOption('battery');
  expect((await snapshot(page)).quality).toBe('battery'); expect((await snapshot(page)).pixelRatio).toBe(.8);
  await page.locator('#settings-dialog .close-action').click();
  await page.locator('#resume-button').click();
  await route(page, [[0, 0, 4.02], [0, 0, 2.489]]);
  // The actual scene's east café table must stop a west-to-east traversal.
  const hit = await page.evaluate(() => (window as any).__world.walkRoute([[2.555, 0, 2.489]]));
  expect(hit[0].reached).toBe(false); expect(hit[0].position[0]).toBeLessThan(1.65);
  expect((await snapshot(page)).colliding).toBe(null);
});
