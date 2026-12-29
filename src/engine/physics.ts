import { ROOM, SPAWN, type Vec3 } from '../world/config';

export interface Collider { minX: number; maxX: number; minY: number; maxY: number; minZ: number; maxZ: number; label: string; radius?: number }
export function boxCollider(x: number, y: number, z: number, w: number, h: number, d: number, label: string): Collider {
  return { minX: x - w / 2, maxX: x + w / 2, minY: y - h / 2, maxY: y + h / 2, minZ: z - d / 2, maxZ: z + d / 2, label };
}

/** Kinematic vertical capsule approximated by a circle in XZ and a standing interval in Y.
 * Fixed small substeps prevent tunnelling. The visible stair treads use one continuous ramp.
 * There is no jump, flight, or player teleport in the exploration controls.
 */
export class Walker {
  readonly radius = 0.24;
  readonly height = 1.72;
  readonly eyeHeight = 1.66;
  position: Vec3 = [...SPAWN];
  velocity: Vec3 = [0, 0, 0];
  grounded = true;
  constructor(public colliders: Collider[]) {}

  reset(position: Vec3) { this.position = [...position]; this.stop(); }
  stop() { this.velocity = [0, 0, 0]; }

  floorAt(x: number, z: number, currentY = this.position[1]): number {
    const s = ROOM.stairs;
    if (x >= s.minX && x <= s.maxX && z <= s.bottomZ && z >= s.topZ) {
      return (s.bottomZ - z) / (s.bottomZ - s.topZ) * s.rise;
    }
    if (z <= ROOM.galleryEdgeZ && currentY >= ROOM.galleryY - 0.25) return ROOM.galleryY;
    return 0;
  }

  overlaps(x: number, y: number, z: number): Collider | undefined {
    return this.colliders.find(c => {
      if (y + this.height <= c.minY + 0.02 || y >= c.maxY - 0.02) return false;
      if (c.radius !== undefined) {
        const dx = x - (c.minX + c.maxX) / 2;
        const dz = z - (c.minZ + c.maxZ) / 2;
        return dx * dx + dz * dz < (c.radius + this.radius) ** 2 - 1e-7;
      }
      const dx = x - Math.max(c.minX, Math.min(c.maxX, x));
      const dz = z - Math.max(c.minZ, Math.min(c.maxZ, z));
      return dx * dx + dz * dz < this.radius * this.radius - 1e-7;
    });
  }

  private moveAxis(axis: 0 | 2, amount: number) {
    const candidate: Vec3 = [...this.position];
    candidate[axis] += amount;
    const floor = this.floorAt(candidate[0], candidate[2]);
    if (floor > this.position[1] + 0.24) return;
    const feet = Math.max(candidate[1], floor);
    if (!this.overlaps(candidate[0], feet, candidate[2])) this.position[axis] = candidate[axis];
  }

  update(dt: number, forward: number, strafe: number, yaw: number, brisk = false) {
    const length = Math.hypot(forward, strafe);
    if (length > 1) { forward /= length; strafe /= length; }
    const speed = brisk ? 3.05 : 2.2;
    const targetX = (strafe * Math.cos(yaw) - forward * Math.sin(yaw)) * speed;
    const targetZ = (-forward * Math.cos(yaw) - strafe * Math.sin(yaw)) * speed;
    const count = Math.max(1, Math.ceil(Math.min(dt, 0.1) / (1 / 120)));
    const step = Math.min(dt, 0.1) / count;
    for (let i = 0; i < count; i++) {
      const damping = 1 - Math.exp(-14 * step);
      this.velocity[0] += (targetX - this.velocity[0]) * damping;
      this.velocity[2] += (targetZ - this.velocity[2]) * damping;
      this.moveAxis(0, this.velocity[0] * step);
      this.moveAxis(2, this.velocity[2] * step);
      const floor = this.floorAt(this.position[0], this.position[2]);
      this.grounded = this.position[1] <= floor + 0.24;
      if (this.grounded) { this.position[1] = floor; this.velocity[1] = 0; }
      else { this.velocity[1] -= 16 * step; this.position[1] = Math.max(floor, this.position[1] + this.velocity[1] * step); }
    }
  }
}
