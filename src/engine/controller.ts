import * as THREE from 'three';
import { Walker } from './physics';

export class FirstPersonController {
  yaw = 0;
  pitch = .035;
  sensitivity = 1;
  active = false;
  reducedMotion = false;
  dragged = false;
  readonly keys = new Set<string>();
  private drag = false;
  private captured = false;
  private frozen = false;
  private abort = new AbortController();
  private stepTime = 0;
  constructor(public walker: Walker, private camera: THREE.PerspectiveCamera, private canvas: HTMLCanvasElement, private pause: () => void, private fallback: () => void) {
    const options = { signal: this.abort.signal };
    document.addEventListener('keydown', event => {
      if (!this.active || this.frozen || event.target instanceof HTMLInputElement || event.target instanceof HTMLSelectElement) return;
      if (['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ShiftLeft', 'ShiftRight'].includes(event.code)) { event.preventDefault(); this.keys.add(event.code); }
    }, options);
    document.addEventListener('keyup', event => this.keys.delete(event.code), options);
    document.addEventListener('mousemove', event => {
      if (!this.active || this.frozen || (document.pointerLockElement !== canvas && !this.drag)) return;
      this.yaw -= event.movementX * .0018 * this.sensitivity;
      this.pitch = THREE.MathUtils.clamp(this.pitch - event.movementY * .0018 * this.sensitivity, -1.2, 1.2);
      if (this.drag && Math.abs(event.movementX) + Math.abs(event.movementY) > 2) this.dragged = true;
    }, options);
    canvas.addEventListener('mousedown', () => { this.drag = true; this.dragged = false; }, options);
    document.addEventListener('mouseup', () => { this.drag = false; }, options);
    document.addEventListener('pointerlockchange', () => {
      // A delayed unlock from sitting must not pause a new walking session.
      if (document.pointerLockElement === canvas) {
        if (this.active) this.captured = true;
        else document.exitPointerLock();
      } else if (this.captured) this.pause();
    }, options);
    window.addEventListener('blur', () => { this.release(); this.pause(); }, options);
    document.addEventListener('visibilitychange', () => { if (document.hidden) { this.release(); this.pause(); } }, options);
  }
  async explore() {
    this.active = true; this.canvas.focus({ preventScroll: true });
    try {
      await this.canvas.requestPointerLock();
      if (!this.active && document.pointerLockElement === this.canvas) document.exitPointerLock();
    } catch { if (this.active) this.fallback(); }
  }
  release() {
    this.active = false; this.captured = false; this.keys.clear(); this.walker.stop(); this.drag = false;
    if (document.pointerLockElement === this.canvas) document.exitPointerLock();
  }
  freeze(frozen: boolean) {
    this.frozen = frozen;
    this.keys.clear();
    this.walker.stop();
    this.drag = false;
  }
  update(dt: number) {
    if (this.active) {
      const key = (code: string) => this.keys.has(code) ? 1 : 0;
      this.yaw += (key('ArrowLeft') - key('ArrowRight')) * dt * 1.35;
      this.pitch = THREE.MathUtils.clamp(this.pitch + (key('ArrowUp') - key('ArrowDown')) * dt, -1.2, 1.2);
      this.walker.update(dt, key('KeyW') - key('KeyS'), key('KeyD') - key('KeyA'), this.yaw, this.keys.has('ShiftLeft') || this.keys.has('ShiftRight'));
    }
    const p = this.walker.position; const moving = this.active && Math.hypot(this.walker.velocity[0], this.walker.velocity[2]) > .2;
    this.stepTime += dt * (moving ? 8 : 0);
    const bob = !this.reducedMotion && moving ? Math.sin(this.stepTime) * .009 : 0;
    this.camera.position.set(p[0], p[1] + this.walker.eyeHeight + bob, p[2]);
    this.camera.rotation.set(this.pitch, this.yaw, 0, 'YXZ');
  }
  dispose() { this.release(); this.abort.abort(); }
}
