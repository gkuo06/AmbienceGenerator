import fs from 'node:fs';
import { Walker, type Collider } from '../src/engine/physics';
import { navigation, type Vec3 } from '../src/world/config';
import { toWindow, toGreenLamp, toGallery, toHearth } from '../tests/routes';

const colliders = JSON.parse(fs.readFileSync('artifacts/phase1/reports/colliders.json', 'utf8')) as Collider[];
const walker = new Walker(colliders, navigation);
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
route([...toWindow, ...toGreenLamp, ...toGallery, ...toHearth]);
