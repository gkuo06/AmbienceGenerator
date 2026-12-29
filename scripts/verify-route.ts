import fs from 'node:fs';
import { Walker, type Collider } from '../src/engine/physics';
import type { Vec3 } from '../src/world/config';

const colliders = JSON.parse(fs.readFileSync('artifacts/colliders.json', 'utf8')) as Collider[];
const walker = new Walker(colliders);
function route(points: Vec3[]) {
  for (const goal of points) {
    let steps = 0;
    while (Math.hypot(goal[0] - walker.position[0], goal[2] - walker.position[2]) > .055 && steps < 2400) {
      const dx = goal[0] - walker.position[0], dz = goal[2] - walker.position[2];
      walker.update(1 / 120, 1, 0, Math.atan2(-dx, -dz)); steps++;
    }
    walker.stop();
    console.log({ goal, reached: steps < 2400, position: walker.position });
    if (steps === 2400) throw new Error('Route blocked');
  }
}
route([[0,0,4.02],[-3.57,0,4.02],[0,0,4.02],[3.4,0,4.02],[3.4,0,3.35],[4.9,0,3.35],[4.9,0,4.1],[6.05,0,4.1],[6.05,3.3,-2.65],[6.05,3.3,-4.2],[-3.85,3.3,-4.2],[-3.85,3.3,-4.08],[-3.85,3.3,-4.2],[6.05,3.3,-4.2],[6.05,3.3,-2.7],[6.05,0,4.1],[4.9,0,4.1],[4.9,0,3.35],[3.4,0,3.35],[3.4,0,4.02],[0,0,4.02],[0,0,-2.35],[-2.68,0,-2.35],[-2.68,0,-2.68]]);
