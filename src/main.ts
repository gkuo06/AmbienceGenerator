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

const canvas = element<HTMLCanvasElement>('world');
const showError = (message: string) => { element('error-message').textContent = message; element('error-panel').hidden = false; };

try { start(); } catch (error) {
  console.error(error); showError('This experience needs WebGL 2. Try a current desktop browser with hardware acceleration enabled.');
}

function start() {
  const lifetime = new AbortController();
  const { signal } = lifetime;
  const params = new URLSearchParams(location.search);
  const local = ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname);
  const testing = local && params.get('test') === '1';
  const developer = testing || (local && (import.meta.env.DEV || params.get('dev') === '1'));
  const renderer = createRenderer(canvas);
  const hearth = testing && params.get('hearth') === 'chair' ? 'chair' : hearthMode(local ? params.get('hearth') : null);
  const revision = hearth === 'original' ? SCENE_REVISION :
    (hearth === 'geometry' || hearth === 'baked' ? 'winter-cafe/hearth-2b3d-v2-' : 'winter-cafe/hearth-2b3d1-v1-') + hearth;
  const world = createWorld(renderer, false, developer && params.get('fireplace') === 'original', hearth);
  const camera = createCamera();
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

  const settings = preferences(signal, applySettings);
  let previousQuality: Quality | undefined;
  let resizePending = true;
  function resize() {
    resizePending = true;
    dev?.interrupt('Resolution changed');
    if (scheduler.active) syncSize();
  }
  function applySettings() {
    controller.sensitivity = settings.sensitivity;
    controller.reducedMotion = settings.reducedMotion;
    document.body.classList.toggle('reduced-motion', settings.reducedMotion);
    dev?.interrupt('Settings changed');
    if (previousQuality !== settings.quality) {
      world.setQuality(settings.quality);
      previousQuality = settings.quality;
      resize();
    }
  }
  function syncSize() {
    if (resizePending) {
      resizeRenderer(renderer, camera, settings.quality);
      resizePending = false;
    }
  }
  function draw() { syncSize(); renderer.render(world.scene, camera); }
  const scheduler = new FrameScheduler({
    player: dt => controller.update(dt),
    environment: (dt, elapsed) => world.update(dt, elapsed, settings.reducedMotion),
    ui: updateNearby,
    render(now, start) {
      dev?.benchmark.beforeDraw();
      draw();
      dev?.record(now, performance.now() - start);
    },
    diagnostics: now => dev?.update(now),
    interrupt: reason => dev?.interrupt(reason),
  });
  window.addEventListener('resize', resize, { signal });
  canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    scheduler.suspend();
    controller.release();
    showError('The graphics connection was interrupted. Reload to reopen the bookshop.');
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
    assetsReady: () => world.study.ready,
  });
  void world.study.ready.then(() => { if (!signal.aborted) dev?.interrupt('Hearth assets settled'); });
  const removeBridge = testing && installTestBridge({
    renderer, controller, walker, camera, canvas, scene: world.scene, seats: SEATS, colliders: world.colliders, assets: world.assets, revision, hearth: world.study.snapshot, updateNearby,
    capture: () => { draw(); return canvas.toDataURL('image/png'); },
    state: () => ({ mode, nearby, currentSeat, ...settings, fps: dev?.api.stats().fps ?? 0 }),
  });
  scheduler.start(() => ({ mode, defaultRate: settings.quality === 'battery' ? 30 : 60, uncapped: !!dev?.benchmark.uncapped }));
  if (import.meta.hot) import.meta.hot.dispose(() => {
    lifetime.abort();
    scheduler.dispose();
    dev?.dispose();
    if (removeBridge) removeBridge();
    controller.dispose();
    world.dispose();
    renderer.dispose();
  });
}
