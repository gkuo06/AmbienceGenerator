export type Vec3 = [number, number, number];

export interface Seat {
  id: 'B' | 'C' | 'D';
  name: string;
  prompt: string;
  approach: Vec3;
  camera: Vec3;
  target: Vec3;
  range: number;
  /** Reserved configuration only. No media is fetched or played in this milestone. */
  media: { mutedVideo: null; music: null; ambience: null };
  mix: { street: number; chatter: number; fireplace: number; genre: null; shuffle: null };
}

export const ROOM = {
  width: 14, depth: 12, height: 7,
  galleryY: 3.3, galleryEdgeZ: -2,
  stairs: { minX: 5.27, maxX: 6.89, topZ: -2, bottomZ: 3.6, rise: 3.3, count: 18 },
} as const;

export const SPAWN: Vec3 = [0, 0, 5];
export const SEATS: Seat[] = [
  { id: 'B', name: 'The window table', prompt: 'Sit by the window',
    approach: [-3.57, 0, 4.02], camera: [-4.73, 1.22, 4.03], target: [-1.6, 1.6, 9.5], range: 1.3,
    media: { mutedVideo: null, music: null, ambience: null },
    mix: { street: 1, chatter: 0.25, fireplace: 0.1, genre: null, shuffle: null } },
  { id: 'C', name: 'Above the pages', prompt: 'Settle into the gallery',
    approach: [-3.85, 3.3, -4.08], camera: [-4.89, 4.52, -3.36], target: [-0.5, 2.1, 5.8], range: 1.3,
    media: { mutedVideo: null, music: null, ambience: null },
    mix: { street: 0.2, chatter: 0.7, fireplace: 0.2, genre: null, shuffle: null } },
  { id: 'D', name: 'By the fire', prompt: 'Sink into the armchair',
    approach: [-2.68, 0, -2.68], camera: [-1.73, 1.14, -3.45], target: [0, 0.88, -5.55], range: 1.35,
    media: { mutedVideo: null, music: null, ambience: null },
    mix: { street: 0.1, chatter: 0.2, fireplace: 1, genre: null, shuffle: null } },
];
