import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Builder } from './builder';
import { createMaterials } from './materials';
import { Furniture } from './furniture';
import { architecture } from './architecture';
import { exterior, createSnow } from './exterior';
import { lighting } from './lighting';
import type { Quality } from '../engine/renderer';
import { AssetLibrary } from '../assets/library';

export function createWorld(renderer: THREE.WebGLRenderer) {
  const assets = new AssetLibrary(renderer);
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#31465e'); scene.fog = new THREE.Fog('#31465e', 19, 65);
  const environment = new RoomEnvironment();
  const pmrem = new THREE.PMREMGenerator(renderer); const environmentMap = pmrem.fromScene(environment, .04);
  scene.environment = environmentMap.texture; scene.environmentIntensity = .24; environment.dispose(); pmrem.dispose();
  const materials = createMaterials(); const b = new Builder(scene); const furniture = new Furniture(b, materials);
  architecture(b, materials, furniture);
  exterior(b, materials, furniture);
  const lights = lighting(b, materials);
  b.flush(); const snow = createSnow(scene);
  return {
    scene, assets, colliders: b.colliders,
    setQuality(quality: Quality) {
      renderer.shadowMap.enabled = quality !== 'battery';
      const size = quality === 'high' ? 2048 : 1024;
      const shadow = lights.key.shadow;
      shadow.mapSize.set(size, size);
      shadow.map?.dispose();
      shadow.map = null;
      renderer.shadowMap.needsUpdate = true;
      snow.points.geometry.setDrawRange(0, quality === 'battery' ? 700 : 1800);
    },
    update(dt: number, time: number, reduced: boolean) { snow.update(dt, time, reduced); lights.update(time, reduced); },
    dispose() {
      assets.dispose(scene);
      lights.key.shadow.dispose();
      environmentMap.dispose();
      scene.clear();
    },
  };
}
