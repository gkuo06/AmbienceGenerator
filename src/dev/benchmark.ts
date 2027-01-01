import type { WebGLRenderer } from 'three';

export function distribution(values: number[]) {
  if (!values.length) return null;
  const sorted = values.slice().sort((a, b) => a - b);
  const rank = (p: number) => sorted[Math.ceil(sorted.length * p) - 1];
  const middle = Math.floor(sorted.length / 2);
  return {
    samples: values.length,
    mean: values.reduce((a, b) => a + b) / values.length,
    median: (sorted[middle] + sorted[sorted.length - 1 - middle]) / 2,
    p95: rank(.95), p99: rank(.99), max: rank(1),
  };
}

interface TimerExtension {
  TIME_ELAPSED_EXT: number;
  GPU_DISJOINT_EXT: number;
  QUERY_COUNTER_BITS_EXT: number;
}

// Query the GPU asynchronously. Never force a pipeline flush or infer GPU time from FPS.
export class GpuTimer {
  private readonly ext: TimerExtension | null;
  private pending: WebGLQuery[] = [];
  private current: WebGLQuery | null = null;
  readonly times: number[] = [];
  unavailable: string | null = null;

  constructor(private gl: WebGL2RenderingContext) {
    this.ext = gl.getExtension('EXT_disjoint_timer_query_webgl2');
    if (!this.ext || !gl.getQuery(this.ext.TIME_ELAPSED_EXT, this.ext.QUERY_COUNTER_BITS_EXT)) {
      this.unavailable = 'WebGL2 elapsed-time queries unavailable';
    }
  }

  begin() {
    if (!this.ext || this.unavailable) return;
    this.poll();
    if (this.unavailable || this.pending.length >= 16) return;
    this.current = this.gl.createQuery();
    if (this.current) this.gl.beginQuery(this.ext.TIME_ELAPSED_EXT, this.current);
  }

  end() {
    if (!this.current || !this.ext) return;
    this.gl.endQuery(this.ext.TIME_ELAPSED_EXT);
    this.pending.push(this.current);
    this.current = null;
  }

  poll() {
    if (!this.ext || this.unavailable) return;
    if (this.gl.isContextLost() || this.gl.getParameter(this.ext.GPU_DISJOINT_EXT)) {
      this.unavailable = 'Disjoint GPU clock or context loss';
      this.times.length = 0;
      this.dispose();
      return;
    }
    while (this.pending.length && this.gl.getQueryParameter(this.pending[0], this.gl.QUERY_RESULT_AVAILABLE)) {
      const query = this.pending.shift()!;
      const ns = this.gl.getQueryParameter(query, this.gl.QUERY_RESULT);
      if (Number.isFinite(ns) && ns > 0) this.times.push(ns / 1e6);
      this.gl.deleteQuery(query);
    }
  }

  dispose() {
    this.end();
    this.pending.forEach(query => this.gl.deleteQuery(query));
    this.pending.length = 0;
  }
}

export interface SampleOptions { samples?: number; warmup?: number; uncapped?: boolean; durationMs?: number }

function report(frames: number[], cpu: number[], gpu: GpuTimer, renderer: WebGLRenderer, warmup: number, uncapped: boolean, first: number) {
  const { render, memory } = renderer.info;
  const frameMs = distribution(frames)!;
  const gpuMs = distribution(gpu.times);
  return {
    warmup, uncapped, fps: 1000 / frameMs.mean, frameMs, cpuMs: distribution(cpu)!, gpuMs,
    gpuUnavailable: gpuMs ? null : gpu.unavailable ?? 'No valid timer results returned',
    elapsedMs: frames.reduce((sum, ms) => sum + ms, 0),
    gaps: { over20ms: frames.filter(ms => ms > 20).length, over33_3ms: frames.filter(ms => ms > 33.3).length,
      firstTimestamp: first, events: frames.flatMap((ms, frame) => ms > 33.3 ? [{ frame, ms,
        timestamp: first + frames.slice(0, frame + 1).reduce((s, dt) => s + dt, 0),
        previousGpuMs: gpu.times.length === frames.length ? gpu.times[frame - 1] ?? null : null, cpuMs: cpu[frame], previousCpuMs: cpu[frame - 1] ?? null }] : []) },
    drawCalls: render.calls, triangles: render.triangles, geometries: memory.geometries,
    textures: memory.textures, width: renderer.domElement.width, height: renderer.domElement.height,
  };
}
export type BenchmarkResult = ReturnType<typeof report>;

export class Benchmark {
  private run?: {
    warmup: number; remaining: number; uncapped: boolean; samples: number;
    frames: number[]; cpu: number[]; gpu: GpuTimer; first: number; previous: number; drain: number;
    durationMs?: number; elapsed: number; done: boolean;
    resolve: (result: BenchmarkResult) => void; reject: (error: Error) => void;
  };
  constructor(private renderer: WebGLRenderer) {}
  get active() { return !!this.run; }
  get uncapped() { return this.run?.uncapped ?? false; }

  measure({ samples = 240, warmup = 60, uncapped = true, durationMs }: SampleOptions = {}) {
    return new Promise<BenchmarkResult>((resolve, reject) => {
      if (this.run) throw new Error('A benchmark is already running');
      if (![samples, warmup].every(Number.isInteger) || samples < 1 || samples > 10000 || warmup < 0 || warmup > 10000) {
        throw new RangeError('Use 1–10000 samples and 0–10000 warm-up frames');
      }
      if (durationMs !== undefined && (!Number.isFinite(durationMs) || durationMs < 1000 || durationMs > 120000))
        throw new RangeError('Use a duration between 1000 and 120000 milliseconds');
      this.run = { warmup, remaining: warmup, samples, uncapped, frames: [], cpu: [], first: NaN, previous: NaN, drain: 0,
        durationMs, elapsed: 0, done: false, gpu: new GpuTimer(this.renderer.getContext() as WebGL2RenderingContext), resolve, reject };
    });
  }

  beforeDraw() {
    const r = this.run;
    if (r && r.remaining === 0 && Number.isFinite(r.previous) && !r.done) r.gpu.begin();
  }

  get lastGpu() { return this.run?.gpu.times.at(-1); }

  afterDraw(timestamp: number, cpuMs: number) {
    const r = this.run;
    if (!r) return;
    r.gpu.end();
    if (r.remaining > 0) { r.remaining--; return; }
    // One anchor timestamp eliminates any interval spanning a seat change or warmup.
    if (Number.isFinite(r.previous) && !r.done) {
      r.frames.push(timestamp - r.previous);
      r.cpu.push(cpuMs);
      r.elapsed += timestamp - r.previous;
      r.done = r.durationMs === undefined ? r.frames.length >= r.samples : r.elapsed >= r.durationMs || r.frames.length >= 10000;
    }
    if (!Number.isFinite(r.first)) r.first = timestamp;
    r.previous = timestamp;
    if (!r.done) return;
    r.gpu.poll();
    if (!r.gpu.unavailable && r.gpu.times.length < r.frames.length && ++r.drain < 8) return;
    this.run = undefined;
    r.gpu.dispose();
    r.resolve(report(r.frames, r.cpu, r.gpu, this.renderer, r.warmup, r.uncapped, r.first));
  }

  cancel(reason: string) {
    const run = this.run;
    if (!run) return;
    this.run = undefined;
    run.gpu.dispose();
    run.reject(new Error(reason));
  }
}
