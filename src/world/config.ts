import type { Navigation, Vec3 } from '../engine/physics';
export type { Vec3 };
// Bump when scene geometry, lighting, or authored camera poses change.
export const SCENE_REVISION = 'winter-cafe/105c306-rail1';

export interface Seat {
  id: 'B' | 'C' | 'D' | 'E' | 'F';
  name: string;
  prompt: string;
  directions: string;
  approach: Vec3;
  camera: Vec3;
  target: Vec3;
  range: number;
  /** Optional furniture footprint for interaction from more than one side. */
  footprint?: { x: number; z: number; width: number; depth: number };
  /** Reserved configuration only. No media is fetched or played in this milestone. */
  media: { mutedVideo: null; music: null; ambience: null };
  mix: { street: number; chatter: number; fireplace: number; genre: null; shuffle: null };
}

// The mezzanine cantilevers just past the shelves, with its depth behind the hearth.
const galleryEdgeZ = -5.15;
export const ROOM = {
  width: 14, depth: 12, height: 7,
  galleryY: 3.3, galleryEdgeZ, galleryBackZ: galleryEdgeZ - 4,
  stairs: { minX: 5.27, maxX: 6.89, topZ: galleryEdgeZ, bottomZ: galleryEdgeZ + 5.6, rise: 3.3, count: 18 },
} as const;

export const SPAWN: Vec3 = [0, 0, 5];

export const navigation: Navigation = {
  spawn: SPAWN,
  floorAt(x, z, currentY) {
    const s = ROOM.stairs;
    if (x >= s.minX && x <= s.maxX && z <= s.bottomZ && z >= s.topZ) {
      return (s.bottomZ - z) / (s.bottomZ - s.topZ) * s.rise;
    }
    if (z <= ROOM.galleryEdgeZ && currentY >= ROOM.galleryY - 0.25) return ROOM.galleryY;
    return 0;
  },
};

export function floorName(y: number) {
  return y > 3.1 ? 'READING GALLERY' : y > .3 ? 'THE STAIRCASE' : 'GROUND FLOOR';
}

// Keep the bar-side edge at X=-2.83 and the 1.20 m cross-aisle centred at Z=1.15.
export const HALL_TABLES = [-.5, 2.8].flatMap(z =>
  [-1.705, 2.155].map(x => ({ x, z, width: 2.25, depth: .85, chairs: 4 } as const))
);
export const WINDOW_TABLE = { x: -4.733, z: 4.35, width: 1.4, depth: .78, reading: true };
export const chairOffset = (depth: number) => depth / 2 + .31;
// Include the curved back in both the collision box and the sit prompt.
export function chairFootprint(x: number, z: number, ry: number) {
  const sideways = Math.abs(ry) === Math.PI / 2;
  return {
    x: x + .03 * Math.sin(ry), z: z + .03 * Math.cos(ry),
    width: sideways ? .57 : .55, depth: sideways ? .55 : .57,
  };
}
const windowNorthZ = WINDOW_TABLE.z - chairOffset(WINDOW_TABLE.depth);
const windowSouthZ = WINDOW_TABLE.z + chairOffset(WINDOW_TABLE.depth);
const entranceTable = HALL_TABLES[3];
const cornerX = entranceTable.x + entranceTable.width / 4;
const cornerZ = entranceTable.z + chairOffset(entranceTable.depth);
export const GALLERY_TABLES = [2.75, -.95, -4.65].map(x => ({
  x, z: ROOM.galleryEdgeZ - .86, radius: .65, floor: ROOM.galleryY,
}));
const [galleryTable] = GALLERY_TABLES;
const galleryChairX = galleryTable.x + chairOffset(2 * galleryTable.radius);
export const HEARTH_CHAIR = { x: -1.73, z: -3.45, width: 1.36, depth: 1.34 };

function seatDistance(seat: Seat, [x, y, z]: Vec3) {
  if (Math.abs(y - seat.approach[1]) >= .35) return Infinity;
  const bounds = seat.footprint;
  if (!bounds) return Math.hypot(x - seat.approach[0], z - seat.approach[2]);
  const dx = Math.max(0, Math.abs(x - bounds.x) - bounds.width / 2);
  const dz = Math.max(0, Math.abs(z - bounds.z) - bounds.depth / 2);
  return Math.hypot(dx, dz);
}

// Both chairs at the window table can be in reach along the same aisle.
export function nearestSeat(position: Vec3): Seat | null {
  let nearest: Seat | null = null;
  let best = Infinity;
  for (const seat of SEATS) {
    const distance = seatDistance(seat, position);
    if (distance < seat.range && distance < best) {
      nearest = seat;
      best = distance;
    }
  }
  return nearest;
}

export const SEATS: Seat[] = [
  { id: 'B', name: 'The window table', prompt: 'Sit by the window',
    directions: 'Turn left at the entrance. Take the chair facing the front windows to watch the snow.',
    approach: [-3.57, 0, windowNorthZ], camera: [WINDOW_TABLE.x, 1.22, windowNorthZ], target: [-1.6, 1.6, 9.5],
    footprint: chairFootprint(WINDOW_TABLE.x, windowNorthZ, Math.PI), range: .95,
    media: { mutedVideo: null, music: null, ambience: null },
    mix: { street: 1, chatter: 0.25, fireplace: 0.1, genre: null, shuffle: null } },
  { id: 'C', name: 'Above the pages', prompt: 'Settle into the gallery',
    directions: 'Turn left at the top of the stairs. The first chair overlooks the espresso bar.',
    approach: [galleryChairX, ROOM.galleryY, ROOM.galleryEdgeZ - 1.9],
    camera: [galleryChairX + .09, 4.78, galleryTable.z - .07], target: [-5.05, .5, -.11], range: 1.3,
    media: { mutedVideo: null, music: null, ambience: null },
    mix: { street: 0.2, chatter: 0.7, fireplace: 0.2, genre: null, shuffle: null } },
  { id: 'D', name: 'By the fire', prompt: 'Sink into the armchair',
    directions: 'Walk down the centre aisle to the rug. Settle into the left armchair by the fire.',
    approach: [-2.68, 0, -2.68], camera: [HEARTH_CHAIR.x, 1.14, HEARTH_CHAIR.z], target: [.55, 1.04, -5.34],
    footprint: HEARTH_CHAIR, range: 1.35,
    media: { mutedVideo: null, music: null, ambience: null },
    mix: { street: 0.1, chatter: 0.2, fireplace: 1, genre: null, shuffle: null } },
  { id: 'E', name: 'By the green lamp', prompt: 'Sit facing the espresso bar',
    directions: 'Turn left at the entrance. Sit with the front window behind you and the espresso bar ahead.',
    approach: [-3.57, 0, windowSouthZ],
    // Frame the lamp and book from just above the aisle side of the chair.
    camera: [WINDOW_TABLE.x + .69, 1.66, windowSouthZ + .31], target: [-6.87, 1.7, 2.5],
    footprint: chairFootprint(WINDOW_TABLE.x, windowSouthZ, 0), range: .95,
    media: { mutedVideo: null, music: null, ambience: null },
    mix: { street: .75, chatter: .65, fireplace: .1, genre: null, shuffle: null } },
  { id: 'F', name: 'The candlelit corner', prompt: 'Sit overlooking the café',
    directions: 'Turn right at the entrance. Take the last chair on the near side of the first long table.',
    approach: [cornerX, 0, cornerZ + .85],
    camera: [cornerX + .52, 1.6, cornerZ + .76], target: [-2.7, .81, -.93],
    footprint: chairFootprint(cornerX, cornerZ, 0), range: .95,
    media: { mutedVideo: null, music: null, ambience: null },
    mix: { street: .35, chatter: .8, fireplace: .25, genre: null, shuffle: null } },
];
