export type Mode = 'welcome' | 'walking' | 'paused' | 'transition' | 'seated';
export type SeatedRate = 60 | 30 | 24 | 15;
export type Channel = 'player' | 'environment' | 'render' | 'ui' | 'media';

export interface FrameTasks {
  player(dt: number): void;
  environment(dt: number, elapsed: number): void;
  render(now: number, start: number): void;
  ui(): void;
  // A future player can use its own clock even when the 3D scene is suspended.
  media?(now: number): void;
  diagnostics?(now: number): void;
  interrupt?(reason: string): void;
}

// Keep fractional deadlines. At 24 FPS on a 60 Hz display the gaps alternate 2 and 3 ticks.
class Cadence {
  private last: number | undefined;
  private next = 0;
  private rate = 0;
  private recoverThrough = 0;

  reset() { this.last = undefined; this.next = 0; }

  step(now: number, rate: number) {
    if (this.rate !== rate) { this.rate = rate; this.next = 0; }
    if (rate && now + .5 < this.next) {
      // A stall can leave regular callbacks straddling the 0.5 ms boundary.
      // Align once to a near tick, then keep the ordinary fractional deadlines.
      if (now > this.recoverThrough || now + 1 < this.next) return;
      this.recoverThrough = 0;
      this.next = now;
    }
    const interval = rate ? 1000 / rate : 0;
    if (!this.next || now - this.next >= interval) {
      // Allow up to 1 ms of correction only after losing a full 60 FPS interval.
      // Eight periods cover recovery jitter without changing the steady cap.
      this.recoverThrough = this.next && rate === 60 ? now + 8 * interval : 0;
      this.next = now;
    }
    this.next += interval;
    const dt = this.last === undefined ? 0 : Math.max(0, now - this.last) / 1000;
    this.last = now;
    return dt;
  }
}

export class FrameScheduler {
  private simulation = new Cadence();
  private animation = new Cadence();
  private drawing = new Cadence();
  private elapsed = 0;
  private lastMode?: Mode;
  private hidden = false;
  private suspended = false;
  private enabled = { player: true, environment: true, render: true, ui: true, media: true };
  private seatedRate: SeatedRate | null = null;
  private frame?: number;

  constructor(private tasks: FrameTasks) {}
  get active() { return !this.hidden && !this.suspended && this.enabled.render; }
  get rate() { return this.seatedRate; }
  get time() { return this.elapsed; }

  private resetClock() {
    this.simulation.reset();
    this.animation.reset();
    this.drawing.reset();
  }

  private changed(reason: string) {
    this.tasks.interrupt?.(reason);
    this.resetClock();
  }

  setHidden(hidden: boolean) {
    if (hidden === this.hidden) return;
    this.hidden = hidden;
    this.changed('Page visibility changed');
  }

  setChannel(channel: Channel, enabled: boolean) {
    this.enabled[channel] = enabled;
    this.changed('Scheduler settings changed');
  }

  setSeatedRate(rate: SeatedRate | null) {
    if (rate !== null && ![60, 30, 24, 15].includes(rate)) throw new RangeError('Invalid seated rate');
    this.seatedRate = rate;
    this.changed('Seated rate changed');
  }

  suspend() {
    this.suspended = true;
    this.changed('3D suspended');
  }
  resume() {
    this.suspended = false;
    this.changed('3D resumed');
  }

  tick(now: number, mode: Mode, defaultRate: number, uncapped: boolean) {
    if (this.hidden) return;
    if (mode !== this.lastMode) {
      this.resetClock();
      this.lastMode = mode;
    }
    const rate = uncapped ? 0 : mode === 'seated' ? this.seatedRate ?? defaultRate : defaultRate;
    const start = performance.now();
    if (this.enabled.media) this.tasks.media?.(now);
    if (!this.suspended && this.enabled.player && mode === 'walking') {
      const dt = this.simulation.step(now, uncapped ? 0 : defaultRate);
      if (dt !== undefined) this.tasks.player(Math.min(.05, dt));
    }
    if (this.enabled.ui) this.tasks.ui();
    if (!this.suspended && this.enabled.environment) {
      const step = this.animation.step(now, rate);
      if (step !== undefined) {
        const dt = Math.min(.1, step);
        this.elapsed += dt;
        this.tasks.environment(dt, this.elapsed);
      }
    }
    if (this.active && this.drawing.step(now, rate) !== undefined) this.tasks.render(now, start);
    this.tasks.diagnostics?.(now);
  }

  start(settings: () => { mode: Mode; defaultRate: number; uncapped: boolean }) {
    if (this.frame !== undefined) return;
    this.setHidden(document.hidden);
    document.addEventListener('visibilitychange', this.visibility);
    const step = (now: number) => {
      this.frame = requestAnimationFrame(step);
      const { mode, defaultRate, uncapped } = settings();
      this.tick(now, mode, defaultRate, uncapped);
    };
    this.frame = requestAnimationFrame(step);
  }

  private visibility = () => this.setHidden(document.hidden);

  dispose() {
    if (this.frame !== undefined) cancelAnimationFrame(this.frame);
    this.frame = undefined;
    document.removeEventListener('visibilitychange', this.visibility);
    this.changed('Scheduler disposed');
  }
}
