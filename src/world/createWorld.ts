import { Delivery, mark } from '../assets/delivery';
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
  const progressive = hearth === 'progressive';
  const assets = new AssetLibrary(renderer, progressive ? new Delivery() : undefined);
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#31465e'); scene.fog = new THREE.Fog('#31465e', 19, 65);
  let environmentMap: THREE.WebGLRenderTarget | undefined;
  function reflection() {
    mark('environmentStart');
    environmentMap?.dispose();
    const environment = new RoomEnvironment();
    const pmrem = new THREE.PMREMGenerator(renderer);
    environmentMap = pmrem.fromScene(environment, .04);
    scene.environment = environmentMap.texture;
    scene.environmentIntensity = .24;
    environment.dispose();
    pmrem.dispose();
    mark('environmentEnd');
  }
  if (!progressive) reflection();
  mark('architecture');
  // Semantic labels also let the authored asset replace only its own instances in global batches.
  const materials = createMaterials(); const b = new Builder(scene, true); const furniture = new Furniture(b, materials);
  const slice = progressive || hearth === 'fireside' || hearth === 'still';
  b.collection('Architecture', () => architecture(b, materials, furniture, hearth !== 'original',
    hearth === 'expanded' || hearth === 'chair' || slice, hearth === 'expanded' || slice, slice));
  b.collection('Exterior', () => exterior(b, materials, furniture));
  const lights = b.collection('Lighting', () => lighting(b, materials));
  b.flush(); const snow = createSnow(scene);
  mark('architectureReady');
  const fireplace = authoredFireplace(scene, assets, !exportMetadata && !originalFireplace, enabled => {
    lights.setAuthoredFireplace(enabled);
    renderer.shadowMap.needsUpdate = true;
  });
  const base = hearthStudy(scene, assets, slice ? 'expanded' : hearth, fireplace.ready, lights.chairContact, () => {
    renderer.shadowMap.needsUpdate = true;
  });
  // Keep the expanded room playable until the entire local finish is ready.
  let closed = false;
  let detail: ReturnType<typeof import('./fireside').install> | undefined;
  let failure: string | undefined;
  const ready = slice ? Promise.all([base.ready, import('./fireside').then(async mod => ({ mod, surfaces: await mod.plates(assets) }))])
  .then(([, {mod, surfaces}]) => {
    if (closed || base.snapshot().state !== 'expanded' || fireplace.snapshot().state !== 'authored') return;
    detail = mod.install(scene, lights, materials, surfaces, hearth === 'still', progressive);
    renderer.shadowMap.needsUpdate = true;
  }).catch(e => {
    failure = String(e);
    if (!closed) console.warn('Keeping the last working fireside setting.', failure);
    return base.ready;
  }) : base.ready;
  const study = {
    ready,
    snapshot: () => {
      const result = base.snapshot();
      return !slice ? result : { ...result, state: detail ? hearth : result.state, failure, detail: detail?.snapshot() };
    },
    dispose() {
      closed = true;
      detail?.restore();
      base.dispose();
    },
  };
  return {
    scene, assets, fireplace, study, reflection, colliders: b.colliders,
    setQuality(quality: Quality) {
      renderer.shadowMap.enabled = quality !== 'battery';
      lights.setQuality(quality);
      const size = quality === 'high' || quality === 'ultra' ? 2048 : quality === 'low' ? 512 : 1024;
      const shadow = lights.key.shadow;
      shadow.mapSize.set(size, size);
      shadow.map?.dispose();
      shadow.map = null;
      renderer.shadowMap.needsUpdate = true;
      snow.points.geometry.setDrawRange(0, quality === 'battery' || quality === 'low' ? 700 : 1800);
    },
    update(dt: number, time: number, reduced: boolean) { snow.update(dt, time, reduced); lights.update(time, reduced); detail?.update(dt, reduced); },
    dispose() {
      study.dispose();
      fireplace.dispose();
      assets.dispose(scene);
      lights.key.shadow.dispose();
      lights.fireShadow.dispose();
      environmentMap?.dispose();
      scene.clear();
    },
  };
}
