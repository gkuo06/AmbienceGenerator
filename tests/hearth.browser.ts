import { test, expect, type Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { toWindow, toGallery, toHearth } from './routes';

const original = [
  JSON.parse(readFileSync('artifacts/phase2b2/original-cameras.json', 'utf8')).views[0],
  ...JSON.parse(readFileSync('artifacts/phase2a/cameras.json', 'utf8')).views,
];
const colliders = JSON.parse(readFileSync('artifacts/phase1/reports/colliders.json', 'utf8'));

async function open(page: Page, mode: string) {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?test=1&hearth=' + mode);
  await page.waitForFunction(() => !!(window as any).__cafe);
  await page.evaluate(() => (window as any).__cafe.assetsReady());
  return page.evaluate(() => {
    const { __world: w, __cafe: api } = window as any;
    const remaining: string[] = [];
    w.scene.traverseVisible((o: any) => {
      if (o.userData.sourceCollections?.includes('HearthStudy') || o.userData.sourceCollection === 'HearthStudy') remaining.push(o.uuid);
    });
    return { study: w.hearth(), fireplace: api.asset().state, remaining, cameras: [api.currentCamera(), ...api.cameras().views],
      colliders: w.colliders, originalFire: w.fireplace().originalVisible,
      resources: performance.getEntriesByType('resource').map(r => r.name).filter(url => url.includes('/hearth/')) };
  });
}

for (const mode of ['geometry', 'baked', 'optimized', 'expanded', 'fireside', 'still', 'progressive']) {
  test(mode + ' preserves six views, paired batches, both stair directions and seated lifecycle', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    const result = await open(page, mode);
    const slice = mode === 'progressive' || mode === 'fireside' || mode === 'still';
    const large = mode === 'expanded' || slice;
    const compact = mode === 'optimized' || large;
    if (slice) {
      expect(result.study.detail).toMatchObject({ static: mode === 'still', removed: 10 });
      expect(await page.evaluate(() => {
        const scene = (window as any).__world.scene;
        let duplicates = 0;
        scene.traverseVisible((o:any) => {
          if (o.userData.sourceCollections?.includes('FiresideProps')) duplicates++;
        });
        return [duplicates, scene.getObjectByName('Vapour').visible, scene.getObjectByName('Convection').visible];
      })).toEqual([0, false, true]);
    }else expect(result.resources.some((u:string) => u.includes('phase2b3e'))).toBe(false);
    expect(result).toMatchObject({ fireplace: 'authored', study: { state: mode, metrics: { meshes: large ? 4 : 2, materials: large ? 3 : 1 } },
      remaining: [], originalFire: 1, colliders });
    expect(result.study.removed).toBeGreaterThan(100);
    if (compact) {
      const requests = result.resources as string[];
      expect(requests.some(url => url.endsWith('salon.glb'))).toBe(false);
      expect(requests.some(url => url.endsWith('east.glb'))).toBe(large);
      if (result.study.loading.codec === 'ktx2') {
        expect(requests.filter(url => url.endsWith('.ktx2'))).toHaveLength(slice ? 5 : 3);
        expect(requests.some(url => url.endsWith('oak.webp'))).toBe(false);
      }
      expect(await page.evaluate(() => {
        const root = (window as any).__world.scene.getObjectByName('HearthStudy');
        const part = (key: string) => root.getObjectByName(key);
        const oat = part('Fauteuil'), fen = part('Fen'), bay = part('Est');
        return oat.material.lightMap.generateMipmaps === false && (!fen ||
          (oat.geometry === fen.geometry && oat.material.map === fen.material.map &&
            bay.material.normalMap === oat.material.normalMap && bay.material.metalnessMap === fen.material.roughnessMap &&
            new Set([oat,fen,bay].map(o => o.material.lightMap)).size === 3));
      })).toBe(true);
    } else {
      expect(result.resources.every(url => url.includes('/hearth/phase2b3d/v2/'))).toBe(true);
      expect(result.resources).toHaveLength(mode === 'baked' ? 3 : 1);
    }
    for (const { id, worldMatrix, projectionMatrix } of original) {
      expect(result.cameras.find((v: any) => v.id === id)).toMatchObject({ worldMatrix, projectionMatrix });
    }
    await page.locator('#explore').click();
    await expect(page.locator('body')).toHaveAttribute('data-mode', 'walking');
    for (const [id, route] of [['B', toWindow], ['C', toGallery], ['D', toHearth]] as const) {
      const walk = await page.evaluate(points => (window as any).__world.walkRoute(points), route);
      expect(walk.every((p: any) => p.reached)).toBe(true);
      await page.keyboard.press('KeyE');
      await page.waitForFunction(goal => (window as any).__cafe.stats().seat === goal &&
        (window as any).__cafe.stats().mode === 'seated', id);
      await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
      if (id === 'D') {
        const frozen = await page.evaluate(() => {
          const { __world: w, __cafe: api } = window as any;
          api.suspend();
          return { landmarks: w.fireplace().landmarks, draws: api.stats().draws };
        });
        const expected = [[573, 87], [441, 691], [785, 583], [896, 618]];
        expect(frozen.landmarks).toHaveLength(4);
        frozen.landmarks.forEach(({ pixel }: any, i: number) =>
          expect(Math.hypot(pixel[0] - expected[i][0], pixel[1] - expected[i][1])).toBeLessThan(2));
        await page.waitForTimeout(350);
        expect(await page.evaluate(() => (window as any).__cafe.stats().draws)).toBe(frozen.draws);
        await page.evaluate(() => (window as any).__cafe.resume());
        await expect.poll(() => page.evaluate(() => (window as any).__cafe.stats().draws)).toBeGreaterThan(frozen.draws);
      }
      await page.locator('#stand').click();
      await expect(page.locator('body')).toHaveAttribute('data-mode', 'walking');
      expect(await page.evaluate(() => (window as any).__world.snapshot().colliding)).toBeNull();
    }
    // Recompile the light-mapped shader without shadow maps on the existing lower tier.
    await page.keyboard.press('Escape');
    await expect(page.locator('#resume')).toBeVisible();
    await page.locator('#settings-open').click();
    await page.locator('#quality').selectOption(mode === 'progressive' ? 'low' : 'battery');
    await page.locator('#settings-dialog .close-action').click();
    await page.locator('#resume-button').click();
    await page.waitForFunction(() => {
      const s = (window as any).__world.snapshot();
      return s.active && ((s.quality === 'battery' && Math.abs(s.pixelRatio - .8) < .0001) ||
        (s.quality === 'low' && Math.abs(s.pixelRatio - Math.sqrt(1280*720/(1440*900))) < .0001));
    });
    expect(await page.evaluate(() => (window as any).__world.hearth().state)).toBe(mode);
    expect(errors).toEqual([]);
  });
}

test('failed model or light texture keeps the procedural pair and authored fireplace on re-entry', async ({ page }) => {
  for (const resource of ['salon.glb', 'indirect.png', 'contact.png']) {
    const url = '**/hearth/**/' + resource;
    await page.route(url, route => route.fulfill({ status: 404 }));
    const failure = await open(page, 'baked');
    expect(failure).toMatchObject({ study: { state: 'fallback', removed: 0 }, colliders, fireplace: 'authored', originalFire: 1 });
    expect(failure.remaining.length).toBeGreaterThan(0);
    await page.unroute(url);
  }
  expect((await open(page, 'baked')).study.state).toBe('baked');
  expect(await open(page, 'unknown')).toMatchObject({ study: { state: 'original' }, resources: [] });
});

test('codec failure retries only the surfaces with WebP and keeps the authored shelf lighting', async ({ page }) => {
  await page.route('**/oak.ktx2', route => route.fulfill({ status: 404 }));
  const info = await open(page, 'expanded');
  expect(info.study).toMatchObject({ state: 'expanded', loading: { codec:'webp' } });
  expect(info.resources.some(url => url.endsWith('oak.webp'))).toBe(true);
  expect(info.remaining).toEqual([]);
});

test('incomplete extensions restore the entire procedural set and allow subsequent re-entry', async ({ page }) => {
  for (const name of ['pair.glb','east.glb','indirect.png','fen.png','east.png','fen-contact.png']) {
    const match = '**/hearth/**/' + name;
    await page.route(match, route => route.fulfill({ status: 404 }));
    const failure = await open(page,'expanded');
    expect(failure.study).toMatchObject({ state:'fallback', removed:0 });
    expect(failure.remaining.length).toBeGreaterThan(0);
    expect(failure.fireplace).toBe('authored');
    await page.unroute(match);
  }
  expect((await open(page,'expanded')).study.state).toBe('expanded');
  expect(await open(page,'original')).toMatchObject({ resources:[], colliders });
});

for (const preset of ['expanded','fireside']) test(preset+' context loss stops drawing and reload recovers the same scene', async ({ page }) => {
  await open(page,preset);
  const lost = await page.evaluate(() => {
    const gl = document.querySelector('canvas')!.getContext('webgl2')!;
    const ext = gl.getExtension('WEBGL_lose_context');
    if (!ext) return false;
    (window as any).loss = ext;
    ext.loseContext();
    return true;
  });
  test.skip(!lost,'WEBGL_lose_context unavailable');
  await expect(page.locator('#error-panel')).toBeVisible();
  const draws = await page.evaluate(() => (window as any).__cafe.stats().draws);
  await page.waitForTimeout(250);
  expect(await page.evaluate(() => (window as any).__cafe.stats().draws)).toBe(draws);
  await page.evaluate(() => new Promise<void>(resolve => {
    document.querySelector('canvas')!.addEventListener('webglcontextrestored', () => resolve(), { once:true });
    (window as any).loss.restoreContext();
  }));
  await page.reload();
  await page.evaluate(() => (window as any).__cafe.assetsReady());
  await expect(page.locator('#error-panel')).toBeHidden();
  expect(await page.evaluate(() => (window as any).__world.hearth().state)).toBe(preset);
});

test('a single rejected salon plate retries WebP, missing finish and unavailable lighting restore intact tiers', async ({page}) => {
  const fail = async (url: string) => page.route('**/'+url, r=>r.fulfill({status:404}));
  await fail('merino.ktx2');
  const atlas = await open(page,'fireside');
  expect(atlas.study.state).toBe('fireside');
  expect(atlas.resources.some((u:string)=>u.endsWith('merino.webp'))).toBe(true);
  if(atlas.study.loading.codec==='ktx2') expect(atlas.resources.some((u:string)=>u.endsWith('salon.webp'))).toBe(false);
  await page.unroute('**/merino.ktx2');
  await fail('cut.webp');
  const setting = await open(page,'fireside');
  expect(setting.study.state).toBe('expanded');
  expect(setting.study.failure).toBeTruthy();
  expect(await page.evaluate(()=>!!(window as any).__world.scene.getObjectByName('Winter salon'))).toBe(false);
  await page.unroute('**/cut.webp');
  await fail('east.png');
  expect((await open(page,'still')).study.state).toBe('fallback');
  await page.unroute('**/east.png');
  await fail('fireplace-v1.glb');
  expect((await open(page,'fireside')).fireplace).toBe('fallback');
  await page.unroute('**/fireplace-v1.glb');
  expect((await open(page,'fireside')).study.state).toBe('fireside');
});

test('active steam, suspension, resume, reduced motion and static comparison use one local clock',async ({page})=>{
  const sample=()=>page.evaluate(()=>{
    const w=(window as any).__world;
    return { time:w.hearth().detail.seconds, steam:w.scene.getObjectByName('Vapour').visible };
  });
  const enter=async (key:string)=>{
    await page.goto('/?test=1&hearth='+key);
    await page.evaluate(()=>(window as any).__cafe.assetsReady());
  };
  await page.emulateMedia({reducedMotion:'no-preference'});
  await enter('fireside');
  await page.locator('#explore').click();
  const first=await sample();
  expect(first.steam).toBe(true);
  await expect.poll(async()=>(await sample()).time).toBeGreaterThan(first.time);
  await page.evaluate(()=>(window as any).__cafe.suspend());
  const a=await sample();
  await page.waitForTimeout(480);
  expect(await sample()).toEqual(a);
  const elapsed=await page.evaluate(async()=>{
    const { __cafe:api, __world:w }=window as any;
    const now=()=>w.hearth().detail.seconds;
    const t=now();
    api.resume();
    for(let i=0;i<30 && t===now();i++)await new Promise(requestAnimationFrame);
    return now()-t;
  });
  expect(elapsed).toBeGreaterThan(0);
  expect(elapsed).toBeLessThanOrEqual(.10001);
  for(const preset of ['still','fireside']){
    if(preset==='fireside')await page.emulateMedia({reducedMotion:'reduce'});
    await enter(preset);
    const stopped=await sample();
    expect(stopped.steam).toBe(false);
    await page.waitForTimeout(360);
    expect(await sample()).toEqual(stopped);
  }
});
