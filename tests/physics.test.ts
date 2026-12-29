import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Walker, boxCollider } from '../src/engine/physics';
import { ROOM, navigation } from '../src/world/config';

function walk(w: Walker, seconds: number, f: number, s: number, yaw = 0) {
  for (let i = 0; i < seconds * 120; i++) w.update(1 / 120, f, s, yaw);
}
test('WASD direction is camera-relative and diagonal movement is normalized', () => {
  const straight = new Walker([], navigation), diagonal = new Walker([], navigation), turned = new Walker([], navigation);
  straight.reset([0, 0, 3]); diagonal.reset([0, 0, 3]); turned.reset([0, 0, 3]);
  walk(straight, 1, 1, 0); walk(diagonal, 1, 1, 1); walk(turned, 1, 1, 0, Math.PI / 2);
  assert.ok(Math.abs(Math.hypot(diagonal.position[0], diagonal.position[2] - 3) - (3 - straight.position[2])) < .001);
  assert.ok(turned.position[0] < -1.8); assert.ok(Math.abs(turned.position[2] - 3) < .001);
});
test('solid furniture and walls block the capsule, including long frames', () => {
  const walker = new Walker([boxCollider(0, .4, 0, 1.4, .8, .8, 'table')], navigation);
  walker.reset([0, 0, 2]);
  for (let i = 0; i < 25; i++) walker.update(.1, 1, 0, 0);
  assert.ok(walker.position[2] >= .64); assert.equal(walker.overlaps(...walker.position), undefined);
  walk(walker, 1, 0, 1); walk(walker, 1, 1, 0); assert.ok(walker.position[2] < 0);
});
test('a continuous east ramp reaches the rear gallery and descends without flying', () => {
  const walker = new Walker([], navigation); walker.reset([6.05, 0, ROOM.stairs.bottomZ + .2]);
  walk(walker, 2.95, 1, 0);
  assert.ok(walker.position[2] < ROOM.galleryEdgeZ); assert.equal(walker.position[1], 3.3);
  walk(walker, 2.95, -1, 0);
  assert.ok(walker.position[2] > ROOM.stairs.bottomZ); assert.equal(walker.position[1], 0);
});
test('stairs cannot be entered through a high side face', () => {
  const walker = new Walker([], navigation); walker.reset([4.9, 0, -3]); walk(walker, 2, 0, 1);
  assert.ok(walker.position[0] < 5.27); assert.equal(walker.position[1], 0);
});
test('the gallery supports upstairs while leaving the hearth floor traversable below', () => {
  const walker = new Walker([], navigation);
  walker.reset([-2, 0, -5.3]); assert.equal(walker.floorAt(-2, -5.3), 0);
  walker.reset([-2, 3.3, -5.3]); assert.equal(walker.floorAt(-2, -5.3), 3.3);
  assert.equal(walker.floorAt(-2, -3), 0);
});
test('round tables block the rim but allow walking past the corners of the bounding box', () => {
  const table = { ...boxCollider(0, 3.7, -6, 1.3, .8, 1.3, 'table'), radius: .65 };
  const walker = new Walker([table], navigation);
  assert.equal(walker.overlaps(.75, 3.3, -6), table);
  assert.equal(walker.overlaps(.74, 3.3, -6.74), undefined);
  assert.equal(walker.overlaps(0, 0, -6), undefined);
});
test('gravity settles a falling player; stop clears momentum', () => {
  const walker = new Walker([], navigation); walker.reset([0, 2, 2]);
  walk(walker, .1, 0, 0); assert.ok(walker.position[1] < 2 && walker.position[1] > 0);
  walk(walker, 1, 0, 0); assert.equal(walker.position[1], 0);
  walk(walker, .5, 1, 0); walker.stop(); assert.deepEqual(walker.velocity, [0, 0, 0]);
});
test('upper railing blocks upstairs without blocking the ground-floor central aisle', () => {
  const rail = boxCollider(-.86, 3.85, ROOM.galleryEdgeZ + .025, 12.27, 1.1, .12, 'rail');
  const walker = new Walker([rail], navigation); walker.reset([0, 3.3, -6.25]); walk(walker, 1, -1, 0);
  assert.ok(walker.position[2] < ROOM.galleryEdgeZ - .25); assert.equal(walker.position[1], 3.3);
  walker.reset([0, 0, 0]); walk(walker, 2, 1, 0); assert.ok(walker.position[2] < -3);
});
