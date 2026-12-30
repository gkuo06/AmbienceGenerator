import { test, expect, type Page } from '@playwright/test';
import fs from 'node:fs';
import type { Collider } from '../src/engine/physics';
import { SEATS } from '../src/world/config';
import { toWindow, toGreenLamp, toGallery, toHearth } from './routes';

const phase1 = process.env.CAFE_TEST_OUTPUT ?? 'artifacts/phase1';
function screenshot(page: Page, name: string) {
  return page.screenshot({ path: `${phase1}/images/${name}.png` });
}

async function snapshot(page: Page) { return page.evaluate(() => (window as any).__world.snapshot()); }
async function capture(page: Page, name: string, yaw: number, pitch: number) {
  await page.evaluate(async ([yaw, pitch]) => {
    (window as any).__world.face(yaw, pitch);
    for (let i = 0; i < 3; i++) await new Promise(requestAnimationFrame);
  }, [yaw, pitch]);
  await screenshot(page, name);
}
async function route(page: Page, waypoints: number[][]) {
  const result = await page.evaluate(points => (window as any).__world.walkRoute(points), waypoints);
  for (const point of result) expect(point.reached, JSON.stringify(result)).toBe(true);
  expect(result.length).toBe(waypoints.length);
}
async function enter(page: Page) {
  await page.goto('/?test=1'); await page.waitForFunction(() => Boolean((window as any).__world));
  await page.evaluate(() => (window as any).__cafe.assetsReady());
  await page.locator('#explore').click();
  await expect.poll(async () => (await snapshot(page)).mode).toBe('walking');
}

async function expectWalkingAt(page: Page, id: string) {
  const seat = SEATS.find(s => s.id === id)!;
  await expect.poll(() => snapshot(page)).toMatchObject({
    mode: 'walking', active: true, position: seat.approach, colliding: null, seat: null,
  });
  await expect(page.locator('#resume')).toBeHidden();
  await expect(page.locator('#world')).toBeFocused();
}

test('complete A → B → E → upstairs C → downstairs D walk and seating circuit', async ({ page }) => {
  const errors: string[] = []; const warnings: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); if (msg.type() === 'warning') warnings.push(msg.text()); });
  await page.goto('/?test=1'); await page.waitForFunction(() => Boolean((window as any).__world));
  await page.evaluate(() => (window as any).__cafe.assetsReady());
  await screenshot(page, '00-welcome');
  await page.locator('#explore').click();
  await expect.poll(async () => (await snapshot(page)).mode).toBe('walking');
  await screenshot(page, '01-entrance-A');
  await route(page, toWindow);
  await expect(page.locator('#sit-prompt')).toBeVisible();
  await page.keyboard.press('KeyE');
  await expect.poll(async () => (await snapshot(page)).seat).toBe('B');
  await expect(page.locator('.topbar')).not.toBeVisible();
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await screenshot(page, '02-window-B');
  await page.locator('#stand').click();
  await expectWalkingAt(page, 'B');
  await route(page, toGreenLamp);
  await expect(page.locator('#prompt-title')).toHaveText('Sit facing the espresso bar');
  await page.keyboard.press('KeyE');
  await expect.poll(async () => (await snapshot(page)).seat).toBe('E');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await expect(page.locator('.topbar')).toBeHidden();
  await screenshot(page, '11-green-lamp-E');
  await page.keyboard.press('Escape');
  await expectWalkingAt(page, 'E');
  await route(page, toGallery);
  let state = await snapshot(page); expect(state.position[1]).toBeCloseTo(3.3, 2); expect(state.nearby).toBe('C');
  await page.keyboard.press('KeyE'); await expect.poll(async () => (await snapshot(page)).seat).toBe('C');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await screenshot(page, '03-gallery-C');
  // Escape should still work after the sit gesture's transient activation expires.
  await page.waitForFunction(() => !navigator.userActivation.isActive, null, { timeout: 15000 });
  await page.keyboard.press('Escape');
  await expectWalkingAt(page, 'C');
  if (state.pointerLocked) await expect.poll(async () => (await snapshot(page)).pointerLocked).toBe(true);
  await route(page, toHearth);
  state = await snapshot(page); expect(state.position[1]).toBe(0); expect(state.nearby).toBe('D');
  // Click-to-sit is exercised on the actual canvas while in interaction range.
  await page.locator('#world').click({ position: { x: 720, y: 400 }, force: true });
  await expect.poll(async () => (await snapshot(page)).seat).toBe('D');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await screenshot(page, '04-hearth-D');
  await page.locator('#stand').click();
  await expectWalkingAt(page, 'D');
  // The rolling FPS window restarts when a seat changes.
  await expect.poll(async () => (await snapshot(page)).fps).toBeGreaterThan(0);
  state = await snapshot(page);
  expect(errors).toEqual([]);
  fs.mkdirSync(`${phase1}/reports`, { recursive: true });
  fs.writeFileSync(`${phase1}/reports/runtime-report.json`, JSON.stringify({ circuit: 'A → B → E → C → D', state, errors, warnings }, null, 2));
});

test('west windows wrap the corner around a solid espresso bar', async ({ page }) => {
  await enter(page);
  await route(page, [[0, 0, 1.15], [3, 0, 1.15]]);
  await capture(page, '08-west-windows', 1.49, .15);
  await route(page, [[-3.3, 0, 1.15], [-3.3, 0, 2.5]]);
  await capture(page, '09-street-corner', 2.34, .04);
  await route(page, [[-3.3, 0, .37]]);
  const blocked = async (x: number, z: number) => {
    const [hit] = await page.evaluate(goal => (window as any).__world.walkRoute([goal]), [x, 0, z]);
    expect(hit.reached).toBe(false);
    return hit.position[0];
  };
  expect(await blocked(-6.8, .37)).toBeCloseTo(-4.315, 1);
  await route(page, [[-3.3, 0, .37], [-3.3, 0, -2.55], [-5.9, 0, -3.7]]);
  expect(await blocked(-8, -3.7)).toBeCloseTo(-6.52, 1);
});

test('the two window prompts follow the closest chair on each side of the table', async ({ page }) => {
  await enter(page);
  const prompt = page.locator('#sit-prompt');
  await route(page, [[-3.57, 0, 4.35]]);
  await expect(prompt).toBeHidden();
  await route(page, [[-3.1, 0, 3.65]]);
  await expect(prompt).toBeHidden();
  await route(page, [[-3.75, 0, 3.65]]);
  await expect(prompt).toBeVisible();
  await route(page, [[-3.75, 0, 3.03], [-4.73, 0, 3.03]]);
  await expect(prompt).toBeVisible();
  await route(page, [[-5.74, 0, 3.03], [-5.74, 0, 3.65]]);
  await expect(prompt).toBeVisible();
  await page.keyboard.press('KeyE');
  await expect.poll(async () => (await snapshot(page)).seat).toBe('B');
  await page.keyboard.press('Escape');
  await expectWalkingAt(page, 'B');
  // Here both chairs are within reach. Switching directions must switch the prompt too.
  await route(page, [[-3.76, 0, 4.25]]);
  expect((await snapshot(page)).nearby).toBe('B');
  await route(page, [[-3.76, 0, 4.45]]);
  expect((await snapshot(page)).nearby).toBe('E');
  await route(page, [[-3.76, 0, 4.25]]);
  expect((await snapshot(page)).nearby).toBe('B');
  await route(page, [[-3.57, 0, 5.1]]);
  expect((await snapshot(page)).nearby).toBe('E');
  await route(page, [[-3.1, 0, 5.1]]);
  await expect(prompt).toBeHidden();
});

test('green lamp view is reachable directly from the entrance and listed in the field guide', async ({ page }) => {
  await page.setViewportSize({ width: 1084, height: 879 });
  await enter(page);
  await expect(page.locator('#seat-count')).toHaveText('5 QUIET SPOTS');
  await route(page, toGreenLamp);
  await expect(page.locator('#sit-prompt')).toBeVisible();
  await page.locator('#world').click({ position: { x: 542, y: 440 }, force: true });
  await expect(page.locator('#seat-name')).toHaveText('By the green lamp');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  const seated = await snapshot(page);
  expect(seated).toMatchObject({ mode: 'seated', seat: 'E', pointerLocked: false, active: false });
  await page.mouse.move(260, 220);
  expect((await snapshot(page)).camera).toEqual(seated.camera);
  await screenshot(page, '12-espresso-view');
  await page.locator('#stand').click();
  await expectWalkingAt(page, 'E');
  await page.keyboard.press('Escape');
  await expect(page.locator('#resume')).toBeVisible();
  await page.locator('#guide-open').click();
  await expect(page.locator('#seat-guide h3')).toHaveText(SEATS.map(s => s.name));
  const lamp = page.locator('#seat-guide li').filter({
    has: page.getByRole('heading', { name: 'By the green lamp', exact: true }),
  });
  await expect(lamp).toContainText('front window behind you');
  await page.locator('#guide-dialog .close-action').click();
  await expect(page.locator('#guide-dialog')).toBeHidden();
});

test('gallery tables have opposing chairs and an open walkway to the bar overlook', async ({ page }) => {
  await page.setViewportSize({ width: 960, height: 729 });
  await enter(page);
  const colliders: Collider[] = await page.evaluate(() => (window as any).__world.colliders);
  const upstairs = colliders.filter(c => c.minY > 3);
  const tables = upstairs.filter(c => c.label === 'table');
  const chairs = upstairs.filter(c => c.label === 'chair');
  const rail = upstairs.find(c => c.label === 'gallery railing')!;
  const shelves = colliders.filter(c => c.label === 'bookcase' && c.minY < 1);
  expect(shelves.length).toBeGreaterThan(0);
  for (const shelf of shelves) {
    const overhang = (rail.minZ + rail.maxZ) / 2 - shelf.maxZ;
    expect(overhang).toBeGreaterThan(0);
    expect(overhang).toBeLessThan(.5);
  }
  expect(tables).toHaveLength(3);
  expect(chairs).toHaveLength(6);
  for (const table of tables) {
    expect(table.radius).toBe(.65);
    const aligned = chairs.filter(c => c.minZ > table.minZ && c.maxZ < table.maxZ);
    expect(aligned.filter(c => c.maxX < table.minX && c.maxX > table.minX - .2)).toHaveLength(1);
    expect(aligned.filter(c => c.minX > table.maxX && c.minX < table.maxX + .2)).toHaveLength(1);
  }
  await route(page, toGallery);
  await route(page, [[4.95, 3.3, -7.8]]);
  await capture(page, '10-mezzanine', 2.09, -.27);
  await route(page, [[.9, 3.3, -7.05]]);
  const [edge] = await page.evaluate(() => (window as any).__world.walkRoute([[.9, 3.3, -4.8]]));
  expect(edge.reached).toBe(false);
  expect(edge.position[2]).toBeCloseTo(rail.minZ - .24, 1);
  await route(page, [[.9, 3.3, -7.05]]);
  await route(page, [[-1.73, 3.3, -7.05]]);
  await expect(page.locator('#sit-prompt')).toBeHidden();
  await route(page, [[-5.9, 3.3, -7.05]]);
  await expect(page.locator('#sit-prompt')).toBeHidden();
  await route(page, [[3.71, 3.3, -7.05]]);
  await expect(page.locator('#sit-prompt')).toBeVisible();
  await page.keyboard.press('KeyE');
  await expect.poll(async () => (await snapshot(page)).seat).toBe('C');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await screenshot(page, '06-gallery-overlook');
});

test('the hearth is discoverable by walking straight ahead and from either side of the chair', async ({ page }) => {
  await page.setViewportSize({ width: 960, height: 729 });
  await enter(page);
  await expect(page.locator('#sit-prompt')).toBeHidden();
  await page.keyboard.down('KeyW');
  await expect(page.locator('#sit-prompt')).toBeVisible({ timeout: 15000 });
  await page.keyboard.up('KeyW');
  await expect(page.locator('#prompt-title')).toHaveText('Sink into the armchair');
  await page.keyboard.press('KeyE');
  await expect.poll(async () => (await snapshot(page)).seat).toBe('D');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await screenshot(page, '07-hearth-coffee');
  await page.keyboard.press('Escape');
  await expectWalkingAt(page, 'D');
  await expect(page.locator('#sit-prompt')).toBeVisible();
  await route(page, [[-2.68, 0, -2.35], [-.65, 0, -2.35], [-.65, 0, -3.25]]);
  expect((await snapshot(page)).nearby).toBe('D');
  await route(page, [[0, 0, -2.35], [0, 0, .5]]);
  await expect(page.locator('#sit-prompt')).toBeHidden();
});

test('both table rows allow cross-traffic and leave the windows and stair clear', async ({ page }) => {
  await enter(page);
  const colliders: Collider[] = await page.evaluate(() => (window as any).__world.colliders);
  const ground = colliders.filter(c => c.minY < 1);
  const tables = ground.filter(c => c.label === 'table');
  const chairs = ground.filter(c => c.label === 'chair');
  expect(tables).toHaveLength(5);
  expect(chairs).toHaveLength(18);
  const windowTable = tables.find(t => t.maxX < -4);
  expect(windowTable).toBeDefined();
  for (const table of tables) {
    const atTable = chairs.filter(c => c.minX > table.minX && c.maxX < table.maxX &&
      c.minZ > table.minZ - .7 && c.maxZ < table.maxZ + .7);
    const perSide = table === windowTable ? 1 : 2;
    expect(atTable.filter(c => c.maxZ < table.minZ)).toHaveLength(perSide);
    expect(atTable.filter(c => c.minZ > table.maxZ)).toHaveLength(perSide);
    if (table !== windowTable && table.maxX < 0) {
      expect(table.minX).toBeCloseTo(-2.83);
      expect(table.maxX).toBeCloseTo(-.58);
    }
  }
  const sill = ground.find(c => c.label === 'window sill' && c.minX < -4.7)!;
  expect(sill.minZ - Math.max(...chairs.map(c => c.maxZ))).toBeGreaterThan(.2);
  // Walk both sides of the central aisle and the cross-aisle between chair backs.
  await route(page, [[-.2, 0, 4.65], [-.2, 0, -2.35], [.65, 0, -2.35], [.65, 0, 1.15]]);
  await capture(page, '13-left-tables', Math.PI / 2, -.36);
  await route(page, [[0, 0, 1.15]]);
  await capture(page, '05-cross-aisle', -Math.PI / 2, -.38);
  await route(page, [[0, 0, .95], [-3.3, 0, .95], [4.3, 0, .95],
    [4.3, 0, 1.35], [-3.3, 0, 1.35], [4.11, 0, 1.35], [4.11, 0, 4.8], [6.05, 0, 4.8]]);
});

test('standing keeps movement and drag look available if mouse recapture fails', async ({ page }) => {
  await enter(page);
  await route(page, toWindow);
  await page.keyboard.press('KeyE');
  await expect(page.locator('#stand')).toBeVisible();
  await page.evaluate(() => {
    HTMLCanvasElement.prototype.requestPointerLock = async () => { throw new DOMException('Denied', 'NotAllowedError'); };
  });
  await page.keyboard.press('Escape');
  await expectWalkingAt(page, 'B');
  await expect(page.locator('#notice')).toBeVisible();
  const before = await snapshot(page);
  await page.mouse.move(500, 400); await page.mouse.down();
  await page.mouse.move(650, 400); await page.mouse.up();
  expect((await snapshot(page)).yaw).not.toBe(before.yaw);
  await page.keyboard.down('KeyS');
  await expect.poll(async () => (await snapshot(page)).position[0]).toBeGreaterThan(before.position[0] + .2);
  await page.keyboard.up('KeyS');
  expect((await snapshot(page)).mode).toBe('walking');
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
  await route(page, toWindow);
  await page.keyboard.press('KeyE'); await expect.poll(async () => (await snapshot(page)).seat).toBe('B');
  await expect(page.locator('#fade')).not.toHaveClass(/visible/);
  await page.keyboard.down('Escape');
  await expectWalkingAt(page, 'B');
  await page.keyboard.down('Escape'); // auto-repeat of the stand key
  await page.keyboard.up('Escape');
  await page.keyboard.down('KeyS');
  await expect.poll(async () => (await snapshot(page)).position[0]).toBeGreaterThan(-3.35);
  await page.keyboard.up('KeyS');
  await page.keyboard.press('Escape');
  await expect(page.locator('#resume')).toBeVisible();
  await page.locator('#settings-open').click(); await page.locator('#quality').selectOption('battery');
  expect((await snapshot(page)).quality).toBe('battery'); expect((await snapshot(page)).pixelRatio).toBe(.8);
  await page.locator('#settings-dialog .close-action').click();
  await page.locator('#resume-button').click();
  await route(page, [[-3.57, 0, 4.65], [0, 0, 4.65], [0, 0, 2.8]]);
  // The actual scene's east café table must stop a west-to-east traversal.
  const hit = await page.evaluate(() => (window as any).__world.walkRoute([[2.155, 0, 2.8]]));
  expect(hit[0].reached).toBe(false); expect(hit[0].position[0]).toBeCloseTo(.79, 1);
  expect((await snapshot(page)).colliding).toBe(null);
});

test('candlelit corner seat faces across the hall', async ({ page }) => {
  await page.setViewportSize({ width: 1146, height: 883 });
  await enter(page);
  await route(page, [[2.72, 0, 4.45]]);
  await expect(page.locator('#prompt-title')).toHaveText('Sit overlooking the café');
  await page.keyboard.press('KeyE');
  await expect.poll(async () => (await snapshot(page)).seat).toBe('F');
  await expect(page.locator('#fade')).toHaveCSS('opacity', '0');
  await screenshot(page, '14-candlelit-F');
  await page.keyboard.press('Escape');
  await expectWalkingAt(page, 'F');
});
