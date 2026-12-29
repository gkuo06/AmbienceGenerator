import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Builder } from './builder';
import { createMaterials } from './materials';
import { Furniture } from './furniture';
import { architecture } from './architecture';
import { exterior, createSnow } from './exterior';
import { lighting } from './lighting';

export function createWorld(renderer: THREE.WebGLRenderer) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#31465e'); scene.fog = new THREE.Fog('#31465e', 19, 65);
  const environment = new RoomEnvironment();
  const pmrem = new THREE.PMREMGenerator(renderer); const environmentMap = pmrem.fromScene(environment, .04);
  scene.environment = environmentMap.texture; scene.environmentIntensity = .24; environment.dispose(); pmrem.dispose();
  const materials = createMaterials(); const b = new Builder(scene); const furniture = new Furniture(b, materials);
  architecture(b, materials, furniture); exterior(b, materials, furniture); const lights = lighting(b, materials);
  b.flush(); const snow = createSnow(scene);
  return {
    scene, colliders: b.colliders, lights, snow,
    update(dt: number, time: number, reduced: boolean) { snow.update(dt, time, reduced); lights.update(time, reduced); },
    dispose() {
      const geometries = new Set<THREE.BufferGeometry>(); const mats = new Set<THREE.Material>(); const textures = new Set<THREE.Texture>();
      scene.traverse(object => { if (object instanceof THREE.Mesh || object instanceof THREE.Points || object instanceof THREE.Sprite) { geometries.add(object.geometry); for (const mat of Array.isArray(object.material) ? object.material : [object.material]) { mats.add(mat); for (const value of Object.values(mat)) if (value instanceof THREE.Texture) textures.add(value); } } });
      geometries.forEach(g => g.dispose()); textures.forEach(t => t.dispose()); mats.forEach(m => m.dispose()); environmentMap.dispose();
    },
  };
}
