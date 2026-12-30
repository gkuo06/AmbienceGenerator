import type { PerspectiveCamera, WebGLRenderer } from 'three';
import { Benchmark, type SampleOptions } from './benchmark';
import { cameraRecord, exportCameras, type CameraPose } from '../engine/camera';
import type { FrameScheduler, Mode, SeatedRate } from '../engine/scheduler';

export type DeveloperContext = {
  renderer: WebGLRenderer;
  camera: PerspectiveCamera;
  scheduler: FrameScheduler;
  seats: CameraPose[];
  revision: string;
  batching: string;
  mode(): Mode;
  quality(): string;
  seat(): CameraPose | null;
  freeze(frozen: boolean): void;
  capture(): string;
  asset?(): unknown;
  assetsReady?(): Promise<void>;
};

function download(href: string, name: string) {
  const a = document.createElement('a');
  a.href = href;
  a.download = name;
  a.click();
}

function saveJSON(value: unknown, name: string) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(value, null, 2)], { type: 'application/json' }));
  download(url, name + '.json');
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function diagnostics(ctx: DeveloperContext) {
  const { renderer, camera, scheduler, revision, batching } = ctx;
  const entrance = camera.clone();
  const benchmark = new Benchmark(renderer);
  const panel = document.createElement('pre');
  panel.id = 'diagnostics';
  panel.hidden = true;
  panel.style.cssText = 'position:fixed;inset:12px auto auto 12px;z-index:1000;pointer-events:none;' +
    'margin:0;padding:13px 16px;background:#111c19ed;border:1px solid #a69a7066;border-radius:5px;' +
    'color:#f6edd8;font:12px/1.6 Consolas,monospace;text-align:left;white-space:pre-wrap';
  document.body.append(panel);
  let lastRefresh = -Infinity, first: number | undefined, frames = 0, total = 0;
  let fps = 0, cpu = 0, message = '';
  const reset = () => { first = undefined; frames = total = cpu = fps = 0; lastRefresh = -Infinity; };
  const api = {
    revision, batching,
    asset: () => ctx.asset?.() ?? null,
    assetsReady: () => ctx.assetsReady?.() ?? Promise.resolve(),
    stats: () => ({
      mode: ctx.mode(), seat: ctx.seat()?.id ?? null, quality: ctx.quality(), active: scheduler.active, seatedRate: scheduler.rate,
      benchmark: benchmark.active, uncapped: benchmark.uncapped,
      fps: scheduler.active ? fps : 0, frameMs: scheduler.active && fps ? 1000 / fps : null,
      cpuMs: scheduler.active && fps ? cpu : null, draws: totalDraws, simulationTime: scheduler.time,
      calls: scheduler.active ? renderer.info.render.calls : 0,
      triangles: scheduler.active ? renderer.info.render.triangles : 0,
      ...renderer.info.memory, width: renderer.domElement.width, height: renderer.domElement.height,
    }),
    cameras: () => exportCameras(camera, renderer, revision, ctx.seats),
    currentCamera() {
      const atEntrance = camera.position.equals(entrance.position) && camera.quaternion.equals(entrance.quaternion);
      return cameraRecord(camera, renderer, revision, ctx.seat() ?? undefined, atEntrance ? 'A' : 'live');
    },
    capture() {
      if (!scheduler.active || benchmark.active || ctx.mode() === 'transition') throw new Error('Resume 3D and finish timing before capture');
      return ctx.capture();
    },
    setSeatedRate(rate: SeatedRate | null) { scheduler.setSeatedRate(rate); },
    suspend() {
      if (ctx.mode() === 'transition') throw new Error('Wait for the transition to finish');
      ctx.freeze(true);
      scheduler.suspend();
    },
    resume() { ctx.freeze(false); scheduler.resume(); },
    cancel: () => benchmark.cancel('Benchmark cancelled'),
    async benchmark(options?: SampleOptions) {
      if (!scheduler.active || ctx.mode() === 'transition') throw new Error('A visible, stable 3D view is required');
      if (benchmark.active) throw new Error('A benchmark is already running');
      const mode = ctx.mode();
      const pose = api.currentCamera();
      const quality = ctx.quality(), seatedRate = scheduler.rate;
      reset();
      try {
        const result = await benchmark.measure(options);
        return {
          ...result, mode, view: pose.id, pose, batching, revision, quality, seatedRate,
          timing: {
            frameMs: 'Intervals between rendered requestAnimationFrame timestamps. Browser refresh limits apply.',
            cpuMs: 'Main-thread wall time from frame tasks through WebGL submission, including any waits.',
            gpuMs: result.gpuMs ? 'EXT_disjoint_timer_query_webgl2 around renderer.render' : null,
          },
        };
      } finally { reset(); }
    },
  };

  let totalDraws = 0;
  const key = (event: KeyboardEvent) => {
    if (!['F3', 'F4', 'F6', 'F7', 'F8', 'F9'].includes(event.code) || event.ctrlKey || event.altKey || event.metaKey) return;
    event.preventDefault();
    if (event.repeat) return;
    lastRefresh = -Infinity;
    try {
      switch (event.code) {
        case 'F3': panel.hidden = !panel.hidden; break;
        case 'F4': download(api.capture(), 'cafe-' + (ctx.seat()?.id ?? ctx.mode()) + '.png'); break;
        case 'F6': saveJSON(api.cameras(), 'cafe-cameras'); break;
        case 'F7': {
          const rates = [null, 60, 30, 24, 15] as const;
          api.setSeatedRate(rates[(rates.indexOf(scheduler.rate) + 1) % rates.length]);
          break;
        }
        case 'F8': if (scheduler.active) api.suspend(); else api.resume(); break;
        case 'F9':
          if (benchmark.active) { api.cancel(); break; }
          message = '';
          void api.benchmark().then(data => {
            const { median, p95, p99 } = data.frameMs;
            message = 'Last ' + data.view + '  ms  p50 ' + median.toFixed(2) + '  p95 ' + p95.toFixed(2) + '  p99 ' + p99.toFixed(2)
              + '\nGPU ms    ' + (data.gpuMs ? data.gpuMs.median.toFixed(2) + ' median' : data.gpuUnavailable);
            saveJSON(data, 'cafe-benchmark-' + data.view);
          }).catch(showError);
      }
    } catch (error) { showError(error); }
  };
  function showError(error: unknown) {
    message = error instanceof Error ? error.message : String(error);
  }

  Object.assign(window, { __cafe: api });
  document.addEventListener('keydown', key);
  return {
    benchmark, api,
    interrupt(reason: string) { benchmark.cancel(reason); reset(); },
    record(now: number, duration: number) {
      totalDraws++;
      benchmark.afterDraw(now, duration);
      if (first === undefined) { first = now; return; }
      frames++; total += duration;
      if (now - first >= 500) {
        fps = frames * 1000 / (now - first);
        cpu = total / frames;
        frames = total = 0;
        first = now;
      }
    },
    update(now: number) {
      if (panel.hidden || now - lastRefresh < 250) return;
      lastRefresh = now;
      const s = api.stats();
      panel.textContent = [
        'L’HIVER  /  ' + s.mode.toUpperCase() + (s.seat ? '  ' + s.seat : '') + '  ·  3D ' + (s.active ? 'active' : 'suspended'),
        s.fps.toFixed(1) + ' FPS   Frame ' + (s.frameMs?.toFixed(2) ?? '—') + ' ms   CPU submit ' + (s.cpuMs?.toFixed(2) ?? '—') + ' ms',
        s.calls + ' draw calls    ' + s.triangles.toLocaleString() + ' triangles',
        s.geometries + ' geometries    ' + s.textures + ' textures    ' + s.width + ' × ' + s.height,
        'Seated FPS  ' + (s.seatedRate ?? 'auto') + '    ' + (s.benchmark ? (s.uncapped ? 'Timing · app cap off' : 'Timing · capped') : batching),
        'F4 PNG    F6 Cameras    F7 Rate    F8 3D    F9 Time',
        message,
      ].filter(Boolean).join('\n');
    },
    dispose() {
      benchmark.cancel('Disposed');
      document.removeEventListener('keydown', key);
      panel.remove();
      Reflect.deleteProperty(window, '__cafe');
    },
  };
}
