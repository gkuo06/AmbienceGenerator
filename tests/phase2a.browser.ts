import { test, expect, type Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { toWindow } from './routes';
import { SEATS } from '../src/world/config';
import { compareFrames } from './frameComparison';

function stats(page: Page) {
  return page.evaluate(() => (window as any).__cafe.stats());
}

test('the normal production URL exposes no developer controls', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('#explore')).toBeVisible();
  expect(await page.evaluate(() => ['__world', '__cafe'].filter(name => name in window))).toEqual([]);
  await expect(page.locator('#diagnostics')).toHaveCount(0);
});

test('F3 metrics, F4 canvas-only capture and F6 camera download work on the developer URL', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?dev=1');
  await page.evaluate(() => (window as any).__cafe.assetsReady());
  const panel = page.locator('#diagnostics');
  await expect(panel).toBeHidden();
  await page.keyboard.press('F3');
  await expect(panel).toBeVisible();
  for (const text of ['WELCOME', '3D active', 'FPS', 'Frame', 'draw calls', 'triangles', 'geometries', 'textures', '1440 × 900']) {
    await expect(panel).toContainText(text);
  }
  await expect.poll(async () => (await stats(page)).fps).toBeGreaterThan(0);
  const screenshot = page.waitForEvent('download');
  await page.keyboard.press('F4');
  const bytes = readFileSync(await (await screenshot).path());
  expect(bytes.subarray(1, 4).toString()).toBe('PNG');
  await page.keyboard.press('F3');
  await expect(panel).toBeHidden();
  const clean = await page.evaluate(() => (window as any).__cafe.capture().split(',')[1]);
  await compareFrames(bytes, Buffer.from(clean, 'base64'));
  await page.setViewportSize({ width: 1024, height: 768 });
  await expect.poll(async () => (await stats(page)).width).toBe(1024);
  const download = page.waitForEvent('download');
  await page.keyboard.press('F6');
  const data = JSON.parse(readFileSync(await (await download).path(), 'utf8'));
  expect(data.views.map((v: { id: string }) => v.id)).toEqual(SEATS.map(s => s.id));
  for (const view of data.views) {
    expect(view.resolution).toEqual({ width: 1024, height: 768 });
    expect(view.aspect).toBeCloseTo(4 / 3);
    expect(view.sceneRevision).toBe(data.sceneRevision);
    expect(view.verticalFov).toBe(67);
    expect(view.exposure).toBe(1.12);
    expect(view.worldMatrix).toHaveLength(16);
    expect(view.projectionMatrix).toHaveLength(16);
    expect(view.quaternion).toHaveLength(4);
  }
});

test('seated limiter, suspension, benchmark cancellation and standing restore the correct state', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?test=1');
  await page.evaluate(() => (window as any).__cafe.assetsReady());
  await page.locator('#explore').click();
  await page.evaluate(path => (window as any).__world.walkRoute(path), toWindow);
  await page.keyboard.press('KeyE');
  await expect.poll(() => stats(page)).toMatchObject({ mode: 'seated', seat: 'B', active: true });
  const capped: number[] = [];
  for (const rate of [60, 30, 24, 15]) {
    await page.keyboard.press('F7');
    expect((await stats(page)).seatedRate).toBe(rate);
    const result = await page.evaluate(() => (window as any).__cafe.benchmark({ warmup: 4, samples: 24, uncapped: false }));
    expect(result.frameMs.samples).toBe(24);
    expect(result.fps).toBeLessThanOrEqual(rate + 2);
    expect(result.frameMs.p99).toBeGreaterThanOrEqual(result.frameMs.p95);
    capped.push(+result.fps.toFixed(2));
  }
  console.log('Measured seated FPS for 60, 30, 24, 15', capped);
  const run = await page.evaluate(() => (window as any).__cafe.benchmark({ samples: 20, warmup: 2 }));
  expect(run.uncapped).toBe(true);
  expect(run.cpuMs.samples).toBe(20);
  expect(run.gpuMs || run.gpuUnavailable).toBeTruthy();
  expect(await stats(page)).toMatchObject({ seatedRate: 15, benchmark: false, uncapped: false });
  await page.keyboard.press('F9');
  expect((await stats(page)).uncapped).toBe(true);
  await page.keyboard.press('F8');
  const frozen = await stats(page);
  expect(frozen).toMatchObject({ seat: 'B', active: false, fps: 0, calls: 0, benchmark: false, uncapped: false });
  await page.keyboard.press('F3');
  await expect(page.locator('#diagnostics')).toContainText('3D suspended');
  await page.waitForTimeout(300);
  expect(await stats(page)).toMatchObject({ draws: frozen.draws, simulationTime: frozen.simulationTime });
  await page.keyboard.press('F8');
  await expect.poll(async () => (await stats(page)).draws).toBeGreaterThan(frozen.draws);
  expect(await stats(page)).toMatchObject({ seat: 'B', active: true, seatedRate: 15 });
  await page.keyboard.press('F8');
  await page.keyboard.press('Escape');
  await expect.poll(() => stats(page)).toMatchObject({ mode: 'walking', active: true, seat: null });
  const state = await page.evaluate(() => (window as any).__world.snapshot());
  expect(state.position).toEqual(SEATS[0].approach);
  expect(state.colliding).toBeNull();
  await page.keyboard.press('F8');
  await page.keyboard.down('w');
  await page.mouse.move(120, 80);
  await page.waitForTimeout(100);
  await page.keyboard.up('w');
  await page.keyboard.press('F8');
  await expect.poll(async () => (await stats(page)).active).toBeTruthy();
  expect(await page.evaluate(() => (window as any).__world.snapshot())).toMatchObject({
    position: state.position, yaw: state.yaw, pitch: state.pitch, keys: [], velocity: [0, 0, 0],
  });
});
