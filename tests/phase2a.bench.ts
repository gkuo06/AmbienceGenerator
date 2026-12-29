import { expect, test, type Page } from '@playwright/test';
import { mkdirSync, writeFileSync, existsSync, readFileSync } from 'node:fs';
import { compareFrames } from './frameComparison';
import { toWindow, toGallery, toHearth, toGreenLamp } from './routes';
import { SEATS, type Vec3 } from '../src/world/config';
import type { BenchmarkResult } from '../src/dev/benchmark';

const dir = 'artifacts/phase2a';
const views = ['A', 'B', 'C', 'D'] as const;

async function enter(page: Page, reduced: boolean) {
  await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
  await page.goto('/?test=1');
  await page.waitForFunction(() => !!(window as any).__cafe);
  await page.locator('#explore').click();
  await expect(page.locator('body')).toHaveAttribute('data-mode', 'walking');
}
async function sit(page: Page, id: string, route: Vec3[]) {
  const results = await page.evaluate(path => (window as any).__world.walkRoute(path), route);
  expect(results.every((r: { reached: boolean }) => r.reached)).toBeTruthy();
  await page.keyboard.press('KeyE');
  await expect(page.locator('body')).toHaveAttribute('data-mode', 'seated');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  const state = await page.evaluate(() => (window as any).__world.snapshot());
  expect(state.seat).toBe(id);
  expect(state.camera).toEqual(SEATS.find(s => s.id === id)!.camera);
  const { live, exported } = await page.evaluate(id => {
    const api = (window as any).__cafe;
    return { live: api.currentCamera(), exported: api.cameras().views.find((v: { id: string }) => v.id === id) };
  }, id);
  expect(exported).toMatchObject(live);
  const delta = live.target.map((n: number, i: number) => n - live.position[i]);
  for (let i = 0; i < 3; i++) {
    expect(-live.worldMatrix[8 + i]).toBeCloseTo(delta[i] / Math.hypot(...delta), 10);
    expect(live.worldMatrix[12 + i]).toBe(live.position[i]);
  }
}
async function stand(page: Page) {
  await page.locator('#stand').click();
  await expect(page.locator('body')).toHaveAttribute('data-mode', 'walking');
}

test('measure entrance and seated B, C and D', async ({ page, browser }) => {
  mkdirSync(dir, { recursive: true });
  await enter(page, false);
  const meta = await page.evaluate(() => {
    const w = window as any;
    const { gpu, quality, pixelRatio, reducedMotion } = w.__world.snapshot();
    return { gpu, quality, pixelRatio, reducedMotion, batching: w.__cafe.batching, revision: w.__cafe.revision };
  });
  expect(meta.batching).toBe('global');
  expect(meta.reducedMotion).toBe(false);
  const results: Record<string, BenchmarkResult[]> = {};
  const paths = { B: toWindow, C: toGallery, D: toHearth };
  for (const view of views) {
    if (view !== 'A') await sit(page, view, paths[view]);
    const runs: BenchmarkResult[] = [];
    for (let i = 0; i < 2; i++) {
      const run = await page.evaluate(() => (window as any).__cafe.benchmark({ warmup: 60, samples: 180, uncapped: true }));
      expect(run.frameMs.samples).toBe(180);
      expect(run.view).toBe(view);
      runs.push(run);
      console.log(view, run.drawCalls, run.triangles, run.fps.toFixed(2), run.cpuMs.mean.toFixed(3), run.gpuMs?.mean ?? run.gpuUnavailable);
    }
    results[view] = runs;
    if (view !== 'A') await stand(page);
  }
  const data = { ...meta, browser: browser.version(), platform: process.platform, at: new Date().toISOString(), views: results };
  writeFileSync(dir + '/after.json', JSON.stringify(data, null, 2) + '\n');
});

test('reference frames', async ({ page }) => {
  await enter(page, true);
  const path = dir + '/reference';
  mkdirSync(path, { recursive: true });
  const changes: Record<string, Awaited<ReturnType<typeof compareFrames>>> = {};
  const save = async (id: string) => {
    const url = await page.evaluate(() => (window as any).__cafe.capture());
    const bytes = Buffer.from(url.split(',')[1], 'base64');
    writeFileSync(path + '/' + id + '.png', bytes);
    const previous = '.local/before/' + id + '.png';
    if (existsSync(previous)) changes[id] = await compareFrames(readFileSync(previous), bytes);
  };
  await save('A');
  const paths: [string, Vec3[]][] = [['B', toWindow], ['E', toGreenLamp], ['C', toGallery], ['D', toHearth],
    ['F', [[-3.3, 0, -2.35], [-3.3, 0, 4.65], [2.72, 0, 4.45]]]];
  for (const [id, route] of paths) {
    await sit(page, id, route);
    await save(id);
    await stand(page);
  }
  const cameras = await page.evaluate(() => (window as any).__cafe.cameras());
  writeFileSync(dir + '/cameras.json', JSON.stringify(cameras, null, 2) + '\n');
  if (Object.keys(changes).length) writeFileSync(dir + '/comparison.json', JSON.stringify(changes, null, 2) + '\n');
});
