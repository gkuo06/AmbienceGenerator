export const pixels = { low: 1280*720, balanced: 1440*900, high: 1920*1080, ultra: 2560*1440 };
export type Tier = keyof typeof pixels;
export type Graphics = Tier | 'auto';
export type SeatRate = 24 | 30 | 60;

export function tier(value: unknown): value is Tier {
  return typeof value === 'string' && Object.hasOwn(pixels,value);
}

export function options(saved: unknown, params = new URLSearchParams()) {
  const raw = saved as { quality?: unknown; limit?: unknown; rate?: unknown } | null;
  const valid = (q: unknown) => tier(q) || q === 'auto' ? q : undefined;
  const quality: Graphics = valid(params.get('quality')) ?? valid(raw?.quality) ?? 'auto';
  const cap = params.get('limit');
  const limit: Tier = tier(cap) ? cap : tier(raw?.limit) ? raw.limit : 'high';
  const rate = (n: unknown) => n === 24 || n === 30 || n === 60 ? n : undefined;
  const seated: SeatRate = rate(Number(params.get('rate'))) ?? rate(raw?.rate) ?? 60;
  return { quality, limit, rate: seated };
}

// A single scalar keeps vertical FOV, CSS size and camera aspect independent
// of the drawing buffer. Floor exactly as WebGLRenderer.setDrawingBufferSize.
export function resolution(width: number, height: number, dpr: number, budget: number) {
  const ratio = Math.min(2, Math.max(.5,dpr), Math.sqrt(budget / (width*height)), 8192/Math.max(width,height));
  return { ratio, width: Math.max(1,Math.floor(width*ratio)), height: Math.max(1,Math.floor(height*ratio)) };
}

const budgets = [518400, 705600, pixels.low, 1100000, pixels.balanced, 1540000, 1800000, pixels.high, 2650000, pixels.ultra];

/** Only complete windows of eligible 60 Hz submissions count. A late task
 * cannot by itself buy or lose a tier. A slow window cancels recovery. */
export class Governor {
  private step = 4;
  private max = 4;
  private previous = 0;
  private begin = 0;
  private waitUntil = 0;
  private frames = 0;
  private missed = 0;
  private gpu: number[] = [];
  private slow = 0;
  private quick = 0;
  private lastDown = -Infinity;
  readonly history: {at:number; budget:number; missed:number; gpu:number|null}[] = [];
  get budget() { return budgets[this.step]; }

  configure(now: number, limit: Tier, native: number) {
    this.max = Math.min(budgets.indexOf(pixels[limit]), budgets.findIndex(b => b >= native) < 0
      ? budgets.length - 1 : budgets.findIndex(b => b >= native));
    this.step = Math.min(this.max, 4);
    this.lastDown = -Infinity;
    this.reset(now);
  }

  private clear() {
    this.frames = this.missed = this.begin = 0;
    this.gpu.length = 0;
  }

  reset(now: number) {
    this.clear();
    this.previous = this.quick = this.slow = 0;
    this.waitUntil = now + 3000;
  }

  sample(now: number, seated: boolean, gpuMs?: number) {
    const dt = now - this.previous;
    this.previous = now;
    if (now < this.waitUntil || dt <= 0 || dt > 90) return false;
    if (!this.begin) this.begin = now;
    this.frames++;
    if (dt > 21) this.missed++;
    if (gpuMs && gpuMs > 0 && gpuMs < 80) this.gpu.push(gpuMs);
    if (now - this.begin < 3000 || this.frames < 45) return false;
    const missed = this.missed / this.frames;
    const gpu = this.gpu.length >= 4 ? this.gpu.sort((a,b)=>a-b)[Math.floor(this.gpu.length/2)] : null;
    this.clear();
    this.slow = missed > .10 || (gpu !== null && gpu > 15.2) ? this.slow + 1 : 0;
    // With no GPU clock only recover toward the initial budget.
    this.quick = missed < .02 && (gpu !== null ? gpu < 9.6 : this.step < 4) ? this.quick + 1 : 0;
    if (this.slow >= (seated ? 4 : 2) && this.step > 0) {
      this.step--;
      this.lastDown = now;
    } else if (this.quick >= (seated ? 12 : 7) && this.step < this.max && now - this.lastDown >= 60000) {
      this.step++;
    } else return false;
    this.history.push({at:now,budget:this.budget,missed,gpu});
    if (this.history.length > 64) this.history.shift();
    this.reset(now);
    this.waitUntil = now + (seated ? 18000 : 9000);
    return true;
  }
}
