import { mark } from './assets/delivery';
import { refine } from './assets/finishes';
import { frame, prepare, reveal } from './engine/entry';
import { Governor, pixels, type Tier } from './engine/graphics';
import { GpuTimer } from './dev/benchmark';
import './style.css';
import { hearthMode } from './world/hearthStudy';
import { createWorld } from './world/createWorld';
import { floorName, navigation, nearestSeat, SCENE_REVISION, SEATS, type Seat } from './world/config';
import { Walker } from './engine/physics';
import { FirstPersonController } from './engine/controller';
import { applyPose, createCamera } from './engine/camera';
import { createRenderer, resizeRenderer, type Quality } from './engine/renderer';
import { FrameScheduler, type Mode } from './engine/scheduler';
import { diagnostics } from './dev/diagnostics';
import { installTestBridge } from './dev/testBridge';
import { preferences } from './settings';
import { createHud, element } from './hud';

mark('module');
const canvas = element<HTMLCanvasElement>('world');
const showError = (message: string) => { element('error-message').textContent = message; element('error-panel').hidden = false; };

function boot() {
  try { start(); } catch (error) {
    console.error(error); showError('This experience needs WebGL 2. Try a current desktop browser with hardware acceleration enabled.');
  }
}
if (document.documentElement.classList.contains('preparing')) void frame().then(frame).then(boot);
else boot();

function start() {
  const lifetime = new AbortController();
  const { signal } = lifetime;
  const params = new URLSearchParams(location.search);
  const local = ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname);
  const testing = local && params.get('test') === '1';
  const developer = testing || (local && (import.meta.env.DEV || params.get('dev') === '1'));
  mark('renderer');
  const renderer = createRenderer(canvas);
  mark('rendererReady');
  const hearth = testing && params.get('hearth') === 'chair' ? 'chair' : hearthMode(local ? params.get('hearth') : null);
  const progressive = hearth === 'progressive';
  let interactive = !progressive, complete = false, lost = false;
  const governor = new Governor();
  let sampler: GpuTimer | undefined;
  let count = 0;
  let finishes: Record<string,string> = {};
  const counter = progressive ? params.get('counter') ?? undefined : undefined;
  const revision = counter === 'west' ? 'winter-cafe/west-2b3g1-v1' : progressive ? 'winter-cafe/runtime-2b3f-v1' : hearth === 'original' ? SCENE_REVISION :
    (hearth === 'fireside' || hearth === 'still' ? 'winter-cafe/hearth-2b3e-v1-' :
      hearth === 'geometry' || hearth === 'baked' ? 'winter-cafe/hearth-2b3d-v2-' : 'winter-cafe/hearth-2b3d1-v1-') + hearth;
  const world = createWorld(renderer, false, developer && params.get('fireplace') === 'original', hearth, counter);
  const camera = createCamera();
  const queue = world.assets.delivery;
  // A watchdog reports stalled module requests as well as graphics initialization.
  const stage = () => !interactive ? 'entrance' : !complete ? 'finishes' :
    world.study.snapshot().state !== hearth || Object.values(finishes).some(v => v === 'compact') ? 'fallback' : 'ready';
  let settle!: () => void;
  const allReady = progressive ? new Promise<void>(resolve => { settle = resolve; }) : world.study.ready;
  const walker = new Walker(world.colliders, navigation);
  let mode: Mode = 'welcome';
  let currentSeat: Seat | null = null, nearby: Seat | null = null;
  let dev: ReturnType<typeof diagnostics> | undefined;
  const hud = createHud(SEATS, signal);
  function pause() {
    if (mode === 'walking') { mode = 'paused'; controller.release(); updateUI(); }
  }
  const controller = new FirstPersonController(walker, camera, canvas, pause,
    () => hud.notice('Mouse capture is unavailable. Drag to look, or use the arrow keys. WASD still moves.'));

  let previousMode: Mode | undefined;
  function updateUI() {
    if (previousMode !== mode) {
      governor.reset(performance.now());
      dev?.interrupt('Application mode changed');
      if (mode === 'transition' || mode === 'walking') {
        controller.freeze(false);
        scheduler.resume();
      }
      previousMode = mode;
    }
    hud.show(mode, currentSeat, nearby);
  }

  function updateNearby() {
    if (mode !== 'walking') { nearby = null; return; }
    nearby = nearestSeat(walker.position);
    hud.proximity(nearby, floorName(walker.position[1]));
  }
  function explore() {
    if (!interactive || lost) return;
    mode = 'walking'; updateUI(); void controller.explore();
  }
  async function transition(change: () => void) {
    const fade = element('fade'); mode = 'transition'; controller.release(); nearby = null; updateUI();
    if (!settings.reducedMotion) { fade.classList.add('visible'); await new Promise(resolve => setTimeout(resolve, 220)); }
    if (signal.aborted) return;
    change();
    if (!settings.reducedMotion) { await new Promise(resolve => requestAnimationFrame(resolve)); fade.classList.remove('visible'); }
  }
  async function sit(seat: Seat) {
    if (mode !== 'walking') return;
    await transition(() => {
      currentSeat = seat; mode = 'seated'; applyPose(camera, seat);
      updateUI(); element('stand').focus({ preventScroll: true });
    });
  }
  async function stand() {
    if (mode !== 'seated' || !currentSeat) return;
    const seat = currentSeat;
    await transition(() => {
      walker.reset(seat.approach); controller.yaw = Math.atan2(seat.approach[0] - seat.camera[0], seat.approach[2] - seat.camera[2]); controller.pitch = -.02;
      controller.update(0); currentSeat = null;
      if (document.hidden || !document.hasFocus()) {
        // Don't recapture input if the user switched windows during the fade.
        mode = 'paused'; updateUI();
      } else explore();
    });
  }
  element('explore').addEventListener('click', explore, { signal });
  element('resume-button').addEventListener('click', explore, { signal });
  element('sit-prompt').addEventListener('click', () => { if (nearby) void sit(nearby); }, { signal });
  element('stand').addEventListener('click', stand, { signal });
  canvas.addEventListener('click', () => {
    if (mode === 'welcome' || mode === 'paused') void explore();
    else if (nearby && mode === 'walking' && !controller.dragged) void sit(nearby);
  }, { signal });
  document.addEventListener('keydown', event => {
    if (event.repeat || document.querySelector('dialog[open]')) return;
    if (event.code === 'KeyE' && nearby && mode === 'walking') { event.preventDefault(); void sit(nearby); }
    if (event.code === 'Escape') {
      if (mode === 'seated') { event.preventDefault(); void stand(); }
      else if (mode === 'walking') pause();
    }
  }, { signal });
  hud.dialogs(() => {
    if (mode === 'walking') mode = 'paused';
    controller.release();
    updateUI();
  });

  const settings = preferences(signal, applySettings, progressive);
  let previousQuality: Quality | undefined;
  let lastLimit: Tier | undefined;
  let resizePending = true;
  function resize() {
    if (progressive) {
      governor.configure(performance.now(),settings.limit,innerWidth*innerHeight*Math.min(devicePixelRatio,2)**2);
      sampler?.dispose();
      sampler = settings.quality === 'auto' ? new GpuTimer(renderer.getContext() as WebGL2RenderingContext) : undefined;
    }
    resizePending = true;
    dev?.interrupt('Resolution changed');
    if (scheduler.active) syncSize();
  }
  function applySettings() {
    controller.sensitivity = settings.sensitivity;
    controller.reducedMotion = settings.reducedMotion;
    document.body.classList.toggle('reduced-motion', settings.reducedMotion);
    dev?.interrupt('Settings changed');
    if (progressive && scheduler.rate !== settings.rate) scheduler.setSeatedRate(settings.rate);
    if (previousQuality !== settings.quality || lastLimit !== settings.limit) {
      lastLimit = settings.limit;
      world.setQuality(settings.quality);
      previousQuality = settings.quality;
      resize();
    }
  }
  function syncSize() {
    if (resizePending) {
      const q = settings.quality;
      const budget = !progressive || q === 'battery' ? undefined : q === 'auto' ? governor.budget : pixels[q];
      resizeRenderer(renderer, camera, q, budget);
      resizePending = false;
    }
  }
  let first = true, installed = false;
  function draw() {
    syncSize();
    if (first) mark('firstSubmit');
    renderer.render(world.scene, camera);
    if (first) { mark('firstDraw'); first = false; }
    if (!complete && !progressive && installed) {
      complete = true;
      mark('complete');
    }
  }
  const scheduler = new FrameScheduler({
    player: dt => controller.update(dt),
    environment: (dt, elapsed) => world.update(dt, elapsed, settings.reducedMotion),
    ui: () => { if (!progressive || mode === 'walking') updateNearby(); },
    render(now, start) {
      const adapt = sampler && complete && !lost && !dev?.benchmark.uncapped &&
        (mode === 'walking' || (mode === 'seated' && scheduler.rate === 60));
      const measure = adapt && !dev?.benchmark.active && ++count % 15 === 0;
      if (measure) sampler!.begin();
      dev?.benchmark.beforeDraw();
      draw();
      if (measure) sampler!.end();
      dev?.record(now, performance.now() - start);
      if (adapt) {
        const sample = dev?.benchmark.active ? dev.benchmark.lastGpu : measure ? sampler!.times.pop() : undefined;
        if (governor.sample(now,mode === 'seated',sample)) resizePending = true;
      }
    },
    diagnostics: now => dev?.update(now),
    interrupt: reason => { governor.reset(performance.now()); dev?.interrupt(reason); },
  });
  window.addEventListener('resize', resize, { signal });
  canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    lost = true;
    sampler?.dispose();
    scheduler.suspend();
    controller.release();
    showError('The graphics connection was interrupted. Reload to reopen the bookshop.');
  }, { signal });
  if (progressive) canvas.addEventListener('webglcontextrestored', () => {
    if (!interactive) { showError('Graphics were reset while preparing the room. Try again.'); return; }
    // Recreate the generated reflection target and cached shadows.
    renderer.shadowMap.autoUpdate = false;
    world.reflection();
    world.setQuality(settings.quality);
    lost = false;
    element('error-panel').hidden = true;
    if (mode === 'walking') pause();
    scheduler.resume();
    resize();
  }, { signal });
  applySettings();
  controller.update(0);
  updateUI();
  if (developer) dev = diagnostics({
    renderer, camera, scheduler, seats: SEATS, revision, batching: 'global',
    mode: () => mode, seat: () => currentSeat, quality: () => settings.quality,
    freeze: frozen => controller.freeze(frozen),
    // Read back immediately, before WebGL discards the drawing buffer. DOM overlays stay out.
    capture() { draw(); return canvas.toDataURL('image/png'); },
    asset: () => world.fireplace.snapshot(),
    assetsReady: () => allReady,
  });
  void world.study.ready.then(() => {
    installed = true;
    mark('nearby');
    if (!signal.aborted) dev?.interrupt('Hearth assets settled');
  });
  const removeBridge = testing && installTestBridge({
    renderer, controller, walker, camera, canvas, scene: world.scene, seats: SEATS, colliders: world.colliders, assets: world.assets, revision, hearth: world.study.snapshot, updateNearby,
    runtime: () => ({ stage: stage(), interactive, complete, lost, finishes, jobs: Object.fromEntries(queue?.records ?? []),
      budget: governor.budget, changes: governor.history, limit: settings.limit, rate: scheduler.rate,
      programs: renderer.info.programs?.length, frozen: !world.scene.matrixWorldAutoUpdate }),
    capture: () => { draw(); return canvas.toDataURL('image/png'); },
    state: () => ({ mode, nearby, currentSeat, ...settings, fps: dev?.api.stats().fps ?? 0 }),
  });
  const run = () => scheduler.start(() => ({ mode, defaultRate: settings.quality === 'battery' ? 30 : 60, uncapped: !!dev?.benchmark.uncapped }));
  async function open() {
    if (!queue) { run(); return; }
    // Let loaders start in parallel with the generated reflection probe.
    await frame();
    signal.throwIfAborted();
    world.reflection();
    await world.study.ready;
    if (signal.aborted || lost) return;
    element('explore').textContent = 'Preparing the light…';
    await frame();
    await prepare(renderer,world.scene,camera,queue);
    if (signal.aborted || lost) return;
    world.update(0,0,settings.reducedMotion);
    mark('shadows');
    draw();
    mark('shadowsReady');
    await frame();
    if (signal.aborted || lost) return;
    interactive = true;
    reveal(settings.reducedMotion);
    run();
    const state = world.study.snapshot().state;
    if (state !== 'progressive') hud.notice('Some furnishings are unavailable. You can explore, or reload to retry.');
    if (state === 'progressive') {
      finishes = await refine(world.scene,world.assets,renderer,world.study.counter());
      if (world.study.counterMissing()) finishes.west = 'compact';
      if (Object.values(finishes).includes('compact') && !signal.aborted) {
        hud.notice('Using lighter textures for this visit. Reload to retry the full detail.');
      }
    }
    if (signal.aborted) return;
    mark('resources');
    // Present the actual promoted samplers before exposing full readiness.
    await frame();
    if (signal.aborted) return;
    complete = true;
    governor.reset(performance.now());
    mark('complete');
    settle();
  }
  void open().catch(error => {
    if (signal.aborted) return;
    console.error(error);
    showError('The bookshop could not finish loading. Please try again.');
    if (progressive) settle();
  });
  function close() {
    if (signal.aborted) return;
    sampler?.dispose();
    lifetime.abort();
    scheduler.dispose();
    dev?.dispose();
    if (removeBridge) removeBridge();
    controller.dispose();
    world.dispose();
    renderer.dispose();
  }
  if (progressive) window.addEventListener('pagehide', e => { if (!e.persisted) close(); }, {signal});
  if (import.meta.hot) import.meta.hot.dispose(close);
}
