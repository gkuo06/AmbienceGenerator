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
import { authoredFireplace } from './fireplaceAsset';
import { hearthStudy, type Hearth } from './hearthStudy';

export function createWorld(renderer: THREE.WebGLRenderer, exportMetadata = false, originalFireplace = false, hearth: Hearth = 'original') {
  if (exportMetadata) hearth = 'original';
  const assets = new AssetLibrary(renderer);
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#31465e'); scene.fog = new THREE.Fog('#31465e', 19, 65);
  const environment = new RoomEnvironment();
  const pmrem = new THREE.PMREMGenerator(renderer); const environmentMap = pmrem.fromScene(environment, .04);
  scene.environment = environmentMap.texture; scene.environmentIntensity = .24; environment.dispose(); pmrem.dispose();
  // Semantic labels also let the authored asset replace only its own instances in global batches.
  const materials = createMaterials(); const b = new Builder(scene, true); const furniture = new Furniture(b, materials);
  b.collection('Architecture', () => architecture(b, materials, furniture, hearth !== 'original',
    hearth === 'expanded' || hearth === 'chair', hearth === 'expanded'));
  b.collection('Exterior', () => exterior(b, materials, furniture));
  const lights = b.collection('Lighting', () => lighting(b, materials));
  b.flush(); const snow = createSnow(scene);
  const fireplace = authoredFireplace(scene, assets, !exportMetadata && !originalFireplace, enabled => {
    lights.setAuthoredFireplace(enabled);
    renderer.shadowMap.needsUpdate = true;
  });
  const study = hearthStudy(scene, assets, hearth, fireplace.ready, lights.chairContact, () => {
    renderer.shadowMap.needsUpdate = true;
  });
  return {
    scene, assets, fireplace, study, colliders: b.colliders,
    setQuality(quality: Quality) {
      renderer.shadowMap.enabled = quality !== 'battery';
      lights.setQuality(quality);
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
      study.dispose();
      fireplace.dispose();
      assets.dispose(scene);
      lights.key.shadow.dispose();
      lights.fireShadow.dispose();
      environmentMap.dispose();
      scene.clear();
    },
  };
}
