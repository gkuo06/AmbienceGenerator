import * as THREE from 'three';
import './style.css';
import { createWorld } from './world/createWorld';
import { SEATS, type Seat, type Vec3 } from './world/config';
import { Walker } from './engine/physics';
import { FirstPersonController } from './engine/controller';

const element = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const canvas = element<HTMLCanvasElement>('world');
const showError = (message: string) => { element('error-message').textContent = message; element('error-panel').hidden = false; };

try { start(); } catch (error) {
  console.error(error); showError('This experience needs WebGL 2. Try a current desktop browser with hardware acceleration enabled.');
}

function start() {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'default' });
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
  const world = createWorld(renderer);
  const camera = new THREE.PerspectiveCamera(67, window.innerWidth / window.innerHeight, .055, 90);
  const walker = new Walker(world.colliders);
  type Mode = 'welcome' | 'walking' | 'paused' | 'seated' | 'transition';
  let mode: Mode = 'welcome'; let currentSeat: Seat | null = null; let nearby: Seat | null = null;
  let quality = 'balanced'; let reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let settingsOverride = false;
  let noticeTimeout: ReturnType<typeof setTimeout>;
  const notice = (text: string) => { clearTimeout(noticeTimeout); element('notice').textContent = text; element('notice').hidden = false; noticeTimeout = setTimeout(() => { element('notice').hidden = true; }, 6500); };
  const controller = new FirstPersonController(walker, camera, canvas, () => {
    if (mode === 'walking') { mode = 'paused'; controller.release(); updateUI(); }
  }, () => notice('Mouse capture is unavailable. Drag to look, or use the arrow keys. WASD still moves.'));

  function updateUI() {
    document.body.dataset.mode = mode;
    element('welcome').hidden = mode !== 'welcome';
    element('resume').hidden = mode !== 'paused';
    element('seat-bar').hidden = mode !== 'seated';
    element('crosshair').hidden = mode !== 'walking';
    element('sit-prompt').hidden = !nearby || mode !== 'walking';
    for (const hud of document.querySelectorAll<HTMLElement>('.hud')) hud.classList.toggle('concealed', mode === 'seated' || mode === 'transition');
    if (currentSeat) element('seat-name').textContent = currentSeat.name;
  }
  function updateNearby() {
    nearby = mode === 'walking' ? SEATS.find(seat => Math.abs(seat.approach[1] - walker.position[1]) < .35 && Math.hypot(seat.approach[0] - walker.position[0], seat.approach[2] - walker.position[2]) < seat.range) ?? null : null;
    element('sit-prompt').hidden = !nearby;
    if (nearby) element('prompt-title').textContent = nearby.prompt;
    element('floor-label').textContent = walker.position[1] > 3.1 ? 'READING GALLERY' : walker.position[1] > .3 ? 'THE STAIRCASE' : 'GROUND FLOOR';
  }
  async function explore() { if (mode === 'seated' || mode === 'transition') return; mode = 'walking'; updateUI(); await controller.explore(); }
  async function transition(change: () => void) {
    const fade = element('fade'); mode = 'transition'; controller.release(); nearby = null; updateUI();
    if (!reducedMotion) { fade.classList.add('visible'); await new Promise(resolve => setTimeout(resolve, 220)); }
    change(); updateUI();
    // Focus after revealing the controls; focusing a hidden button is ignored by browsers.
    if (currentSeat) element('stand').focus({ preventScroll: true });
    else element('resume-button').focus({ preventScroll: true });
    if (!reducedMotion) { await new Promise(resolve => requestAnimationFrame(resolve)); fade.classList.remove('visible'); }
  }
  async function sit(seat: Seat) {
    if (mode !== 'walking') return;
    await transition(() => {
      currentSeat = seat; mode = 'seated'; camera.position.fromArray(seat.camera); camera.lookAt(new THREE.Vector3(...seat.target));
    });
  }
  async function stand() {
    if (mode !== 'seated' || !currentSeat) return;
    const seat = currentSeat;
    await transition(() => {
      walker.reset(seat.approach); controller.yaw = Math.atan2(seat.approach[0] - seat.camera[0], seat.approach[2] - seat.camera[2]); controller.pitch = -.02;
      controller.update(0); currentSeat = null; mode = 'paused';
    });
  }
  element('explore').addEventListener('click', explore);
  element('resume-button').addEventListener('click', explore);
  element('sit-prompt').addEventListener('click', () => { if (nearby) void sit(nearby); });
  element('stand').addEventListener('click', stand);
  canvas.addEventListener('click', () => {
    if (mode === 'welcome' || mode === 'paused') void explore();
    else if (nearby && mode === 'walking' && !controller.dragged) void sit(nearby);
  });
  document.addEventListener('keydown', event => {
    if (event.repeat || document.querySelector('dialog[open]')) return;
    if (event.code === 'KeyE' && nearby && mode === 'walking') { event.preventDefault(); void sit(nearby); }
    if (event.code === 'Escape' && mode === 'seated') { event.preventDefault(); void stand(); }
  });
  for (const name of ['guide', 'settings']) {
    const dialog = element<HTMLDialogElement>(`${name}-dialog`);
    element(`${name}-open`).addEventListener('click', () => { if (mode === 'walking') mode = 'paused'; controller.release(); updateUI(); dialog.showModal(); });
    dialog.querySelectorAll('button').forEach(button => button.addEventListener('click', () => dialog.close()));
    dialog.addEventListener('click', event => { if (event.target === dialog) { const r = dialog.getBoundingClientRect(); if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close(); } });
  }
  function saveSettings() { try { localStorage.setItem('lhiver-settings', JSON.stringify({ quality, reducedMotion, sensitivity: controller.sensitivity })); } catch { /* Storage can be disabled; the experience still works. */ } }
  try {
    const saved = JSON.parse(localStorage.getItem('lhiver-settings') ?? 'null');
    if (saved) { quality = ['balanced', 'battery', 'high'].includes(saved.quality) ? saved.quality : 'balanced'; reducedMotion = typeof saved.reducedMotion === 'boolean' ? saved.reducedMotion : reducedMotion; controller.sensitivity = Math.max(.4, Math.min(1.8, Number(saved.sensitivity) || 1)); settingsOverride = true; }
  } catch { /* Ignore obsolete local preferences. */ }
  function resize() {
    const ratio = quality === 'high' ? Math.min(devicePixelRatio, 1.75) : quality === 'battery' ? .8 : Math.min(devicePixelRatio, 1.25, 1920 / innerWidth);
    renderer.setPixelRatio(ratio); renderer.setSize(innerWidth, innerHeight);
    camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  }
  function applySettings() {
    controller.reducedMotion = reducedMotion; document.body.classList.toggle('reduced-motion', reducedMotion);
    element<HTMLSelectElement>('quality').value = quality; element<HTMLInputElement>('reduced-motion').checked = reducedMotion; element<HTMLInputElement>('sensitivity').value = String(controller.sensitivity);
    renderer.shadowMap.enabled = quality !== 'battery'; const shadowSize = quality === 'high' ? 2048 : 1024;
    world.lights.key.shadow.mapSize.set(shadowSize, shadowSize); world.lights.key.shadow.map?.dispose(); world.lights.key.shadow.map = null;
    renderer.shadowMap.needsUpdate = true; world.snow.points.geometry.setDrawRange(0, quality === 'battery' ? 700 : 1800); resize();
  }
  element('quality').addEventListener('change', event => { quality = (event.target as HTMLSelectElement).value; applySettings(); saveSettings(); });
  element('reduced-motion').addEventListener('change', event => { reducedMotion = (event.target as HTMLInputElement).checked; settingsOverride = true; applySettings(); saveSettings(); });
  element('sensitivity').addEventListener('input', event => { controller.sensitivity = Number((event.target as HTMLInputElement).value); saveSettings(); });
  window.matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', event => { if (!settingsOverride) { reducedMotion = event.matches; applySettings(); } });
  window.addEventListener('resize', resize);
  canvas.addEventListener('webglcontextlost', event => { event.preventDefault(); controller.release(); showError('The graphics connection was interrupted. Reload to reopen the bookshop.'); });
  applySettings(); controller.update(0); updateUI();
  let last = performance.now(), elapsed = 0, frame = 0, totalFrameMs = 0, measuredFrames = 0, averageFps = 0;
  let disposed = false;
  function animate(now: number) {
    if (disposed) return;
    frame = requestAnimationFrame(animate);
    if (document.hidden) { last = now; return; }
    const ms = now - last;
    if (ms < (quality === 'battery' ? 1000 / 30 : 1000 / 60) - .6) return;
    last = now; const dt = Math.min(ms / 1000, .05); elapsed += dt;
    if (mode !== 'seated' && mode !== 'transition') controller.update(dt);
    updateNearby(); world.update(dt, elapsed, reducedMotion); renderer.render(world.scene, camera);
    totalFrameMs += ms; measuredFrames++;
    if (measuredFrames >= 120) { averageFps = 1000 / (totalFrameMs / measuredFrames); totalFrameMs = 0; measuredFrames = 0; }
  }
  frame = requestAnimationFrame(animate);
  // Explicitly opt-in, localhost-only test instrumentation. No debug movement UI ships.
  if (new URLSearchParams(location.search).has('test') && ['localhost', '127.0.0.1'].includes(location.hostname)) {
    const context = renderer.getContext(); const rendererInfo = context.getExtension('WEBGL_debug_renderer_info');
    const gpu = rendererInfo ? context.getParameter(rendererInfo.UNMASKED_RENDERER_WEBGL) : 'unavailable';
    Object.assign(window, { __world: {
      snapshot: () => ({ mode, position: [...walker.position], camera: camera.position.toArray(), yaw: controller.yaw, pitch: controller.pitch, velocity: [...walker.velocity], keys: [...controller.keys], active: controller.active, seat: currentSeat?.id ?? null, nearby: nearby?.id ?? null, colliding: walker.overlaps(...walker.position)?.label ?? null, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles, fps: averageFps, reducedMotion, quality, pixelRatio: renderer.getPixelRatio(), pointerLocked: document.pointerLockElement === canvas, gpu }),
      seats: SEATS, colliders: world.colliders,
      face: (yaw: number, pitch = 0) => { controller.yaw = yaw; controller.pitch = pitch; },
      /** Advance the production physics over a route at a fixed timestep; never teleport. */
      walkRoute: (route: Vec3[]) => {
        const results = [];
        for (const goal of route) {
          let steps = 0;
          while (Math.hypot(goal[0] - walker.position[0], goal[2] - walker.position[2]) > .055 && steps < 2400) {
            const dx = goal[0] - walker.position[0], dz = goal[2] - walker.position[2];
            controller.yaw = Math.atan2(-dx, -dz); walker.update(1 / 120, 1, 0, controller.yaw); steps++;
          }
          walker.stop(); results.push({ goal, position: [...walker.position], steps, reached: steps < 2400 && Math.abs(goal[1] - walker.position[1]) < .15 });
          if (steps === 2400) break;
        }
        controller.update(0); updateNearby(); return results;
      },
    } });
  }
  if (import.meta.hot) import.meta.hot.dispose(() => { disposed = true; cancelAnimationFrame(frame); controller.dispose(); world.dispose(); renderer.dispose(); });
}
