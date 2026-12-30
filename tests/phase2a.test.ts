import { test } from 'node:test';
import assert from 'node:assert/strict';
import { BoxGeometry, Group, InstancedMesh, MeshStandardMaterial, Texture, type WebGLRenderer } from 'three';
import { Benchmark, distribution } from '../src/dev/benchmark';
import { FrameScheduler } from '../src/engine/scheduler';
import { Resources } from '../src/assets/resources';
import { textureRepeat } from '../src/assets/library';

function clock() {
  const ticks = { player: [] as number[], environment: [] as number[], ui: 0, draws: 0, media: 0 };
  const scheduler = new FrameScheduler({
    player(dt) { ticks.player.push(dt); },
    environment(dt) { ticks.environment.push(dt); },
    ui() { ticks.ui++; },
    render() { ticks.draws++; },
    media() { ticks.media++; },
  });
  return { scheduler, ticks };
}

test('seated rates include fractional cadences, respect refresh limits and leave walking unchanged', () => {
  for (const hz of [30, 60, 120, 144, 240]) {
    for (const rate of [60, 30, 24, 15] as const) {
      const { scheduler, ticks } = clock();
      scheduler.setSeatedRate(rate);
      for (let i = 0; i < 2 * hz; i++) scheduler.tick(i * 1000 / hz, 'seated', 30, false);
      assert.equal(ticks.draws, Math.min(hz, rate) * 2, hz + ' Hz at ' + rate + ' FPS');
      assert.equal(ticks.player.length, 0);
      assert.equal(ticks.environment.length, ticks.draws);
      assert.ok(scheduler.time > 1.9);
      for (let i = 2 * hz; i < 3 * hz; i++) scheduler.tick(i * 1000 / hz, 'walking', 30, false);
      assert.equal(ticks.player.length, 30);
      const draws = ticks.draws;
      for (let i = 3 * hz; i < 4 * hz; i++) scheduler.tick(i * 1000 / hz, 'seated', 30, true);
      assert.equal(ticks.draws - draws, hz);
    }
  }
});

test('independent channels and full suspension keep the UI and media clock available', () => {
  const { scheduler, ticks } = clock();
  const step = (now: number) => scheduler.tick(now, 'walking', 60, false);
  scheduler.setChannel('render', false);
  step(0);
  assert.deepEqual(ticks, { player: [0], environment: [0], ui: 1, media: 1, draws: 0 });
  scheduler.setChannel('render', true);
  scheduler.setChannel('environment', false);
  scheduler.setChannel('media', false);
  step(20);
  assert.deepEqual(ticks, { player: [0, 0], environment: [0], ui: 2, media: 1, draws: 1 });
  scheduler.setChannel('environment', true);
  scheduler.setChannel('media', true);
  scheduler.setChannel('ui', false);
  scheduler.setChannel('player', false);
  step(40);
  assert.deepEqual(ticks, { player: [0, 0], environment: [0, 0], ui: 2, media: 2, draws: 2 });
  scheduler.setChannel('ui', true);
  scheduler.setChannel('player', true);
  scheduler.suspend();
  step(1e5);
  assert.deepEqual(ticks, { player: [0, 0], environment: [0, 0], ui: 3, media: 3, draws: 2 });
  scheduler.resume();
  step(2e5);
  assert.equal(ticks.player.at(-1), 0);
  assert.equal(scheduler.time, 0);
  step(3e5);
  assert.equal(ticks.player.at(-1), .05);
  assert.equal(scheduler.time, .1);
  scheduler.setHidden(true);
  step(4e5);
  scheduler.setHidden(false);
  step(5e5);
  assert.equal(ticks.player.at(-1), 0);
  assert.equal(scheduler.time, .1);
  assert.equal(ticks.draws, 5);
});

test('frame statistics use a midpoint median, nearest-rank tails and preserve input order', () => {
  const values = Array.from({ length: 100 }, (_, i) => 100 - i);
  assert.deepEqual(distribution(values), { samples: 100, mean: 50.5, median: 50.5, p95: 95, p99: 99, max: 100 });
  assert.equal(values[0], 100);
  assert.equal(distribution([]), null);
});

test('a benchmark excludes warmup, restores the cap and reports missing GPU timers explicitly', async () => {
  const bench = new Benchmark({
    getContext: () => ({ getExtension: () => null }), info: { render: {}, memory: {} }, domElement: {},
  } as unknown as WebGLRenderer);
  const run = bench.measure({ samples: 3, warmup: 1 });
  assert.ok(bench.uncapped);
  await assert.rejects(bench.measure(), /already/);
  for (const time of [0, 100, 110, 130, 160]) {
    bench.beforeDraw();
    bench.afterDraw(time, 2);
  }
  const result = await run;
  assert.equal(result.frameMs.median, 20);
  assert.equal(result.cpuMs.mean, 2);
  assert.equal(result.gpuMs, null);
  assert.match(result.gpuUnavailable!, /unavailable/);
  assert.ok(!bench.uncapped);
  const cancelled = bench.measure({ uncapped: false });
  bench.cancel('visibility');
  await assert.rejects(cancelled, /visibility/);
  assert.ok(!bench.active);
  await assert.rejects(bench.measure({ samples: 0 }), RangeError);
});

test('a disjoint GPU clock discards previously returned timings and cleans up queries', async () => {
  let disjoint = false, deleted = 0;
  const gl = {
    getExtension: () => ({}), getQuery: () => 32, isContextLost: () => false,
    getParameter: () => disjoint, createQuery: () => ({}), beginQuery() {}, endQuery() {},
    getQueryParameter: () => 1e6, deleteQuery() { deleted++; },
  };
  const bench = new Benchmark({
    getContext: () => gl, info: { render: {}, memory: {} }, domElement: {},
  } as unknown as WebGLRenderer);
  const run = bench.measure({ warmup: 0, samples: 3 });
  for (let i = 0; i <= 3; i++) {
    bench.beforeDraw();
    if (i === 3) disjoint = true;
    bench.afterDraw(16 * i, 1);
  }
  const result = await run;
  assert.equal(result.gpuMs, null);
  assert.match(result.gpuUnavailable!, /Disjoint/);
  assert.equal(result.frameMs.samples, 3);
  assert.equal(deleted, 3);
});

test('duration benchmarks exclude warmup and measure elapsed rendered time despite slow frames', async () => {
  const bench = new Benchmark({getContext: () => ({getExtension: () => null}),
    info: {render: {}, memory: {}}, domElement: {}} as unknown as WebGLRenderer);
  await assert.rejects(bench.measure({durationMs: 0}), RangeError);
  const run=bench.measure({durationMs:1000,warmup:1,samples:1,uncapped:false});
  for(const time of [0,5000,5200,5500,5990]){bench.beforeDraw();bench.afterDraw(time,2);}
  assert.ok(bench.active);
  bench.beforeDraw();bench.afterDraw(6020,2);
  const result=await run;
  assert.equal(result.elapsedMs,1020);
  assert.equal(result.frameMs.samples,4);
  assert.equal(result.gaps.over33_3ms,3);
  assert.equal(bench.active,false);
});

test('physical texture size and shared resource disposal include instance buffers', () => {
  assert.deepEqual(textureRepeat({ surfaceMetres: [3, 1], tileMetres: [.5, 2] }), [6, .5]);
  assert.throws(() => textureRepeat({ surfaceMetres: [0, 1], tileMetres: [1, 1] }), RangeError);
  const resources = new Resources();
  const root = new Group();
  const map = new Texture();
  const geometry = new BoxGeometry();
  const material = new MeshStandardMaterial({ map });
  const a = new InstancedMesh(geometry, material, 1), b = new InstancedMesh(geometry, material, 1);
  root.add(a, b);
  let disposed = 0;
  const count = () => disposed++;
  map.addEventListener('dispose', count);
  geometry.addEventListener('dispose', count);
  material.addEventListener('dispose', count);
  for (const mesh of [a, b]) mesh.addEventListener('dispose', count);
  resources.collect(root);
  resources.collect(root);
  resources.dispose();
  resources.dispose();
  assert.equal(disposed, 5);
});
