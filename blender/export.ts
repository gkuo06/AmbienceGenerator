import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { createWorld } from '../src/world/createWorld';
import { createRenderer } from '../src/engine/renderer';
import { applyPose, createCamera, exportCameras } from '../src/engine/camera';
import { SCENE_REVISION, SEATS } from '../src/world/config';
import landmarks from './landmarks.json';

// This entry is served by the isolated development command, never imported by main.ts.
if (!import.meta.env.DEV || !['127.0.0.1', 'localhost', '[::1]'].includes(location.hostname)) {
  throw new Error('Scene export is restricted to local development');
}
const renderer = createRenderer(document.querySelector('canvas')!);
const world = createWorld(renderer, true);
const camera = createCamera();
const seat = SEATS.find(s => s.id === 'D')!;
world.setQuality('balanced');
world.update(0, 0, true);
world.scene.updateMatrixWorld(true);

function capture(width: number, height: number) {
  renderer.setPixelRatio(1);
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  applyPose(camera, seat);
  renderer.render(world.scene, camera);
  const points = landmarks.points.map(point => {
    const p = new THREE.Vector3(...point.world as [number, number, number]).project(camera);
    return { ...point, pixel: [(p.x + 1) * width / 2, (1 - p.y) * height / 2], inFrame: Math.abs(p.x) <= 1 && Math.abs(p.y) <= 1 };
  });
  return { png: renderer.domElement.toDataURL('image/png'), cameras: exportCameras(camera, renderer, SCENE_REVISION, SEATS), landmarks: points };
}

async function exportScene() {
  const scene = new THREE.Scene();
  const variants = new Map<string, THREE.Material>();
  const owned: THREE.Material[] = [];
  const objects: { name: string; collection: string; matrix: number[]; bounds: number[][]; triangles: number; sourceInstance: number | null }[] = [];
  const excluded: { type: string; reason: string; count: number }[] = [];
  const lights: object[] = [];
  const omitted = (type: string, reason: string, count = 1) => {
    const record = excluded.find(r => r.type === type && r.reason === reason);
    if (record) record.count += count; else excluded.push({ type, reason, count });
  };
  function material(source: THREE.Material, tint: THREE.Color) {
    const key = source.uuid + ':' + tint.toArray().join(',');
    if (variants.has(key)) return variants.get(key)!;
    let copy: THREE.Material;
    if (source instanceof THREE.MeshLambertMaterial) {
      copy = new THREE.MeshStandardMaterial({ color: source.color, map: source.map, roughness: 1, side: source.side });
    } else copy = source.clone();
    if ('color' in copy && copy.color instanceof THREE.Color) copy.color.multiply(tint);
    copy.name = `${source.type}_${variants.size.toString().padStart(3, '0')}`;
    variants.set(key, copy); owned.push(copy);
    return copy;
  }
  function addMesh(source: THREE.Mesh, matrix: THREE.Matrix4, tint: THREE.Color, collection: string, instance: number | null) {
    const sourceMaterials = Array.isArray(source.material) ? source.material : [source.material];
    if (sourceMaterials.some(m => m instanceof THREE.ShaderMaterial)) {
      omitted('ShaderMaterial', 'Nine procedural flame planes require the original GLSL; omitted from GLB.');
      return;
    }
    const materials = sourceMaterials.map(m => material(m, tint));
    const copy = new THREE.Mesh(source.geometry, Array.isArray(source.material) ? materials : materials[0]);
    copy.name = `${collection}_${objects.length.toString().padStart(5, '0')}`;
    copy.matrix.copy(matrix); copy.matrixAutoUpdate = false;
    copy.userData = { sourceCollection: collection, sourceInstance: instance, sourceType: source.type };
    scene.add(copy);
    source.geometry.computeBoundingBox();
    const bounds = source.geometry.boundingBox!.clone().applyMatrix4(matrix);
    objects.push({ name: copy.name, collection, matrix: matrix.toArray(), bounds: [bounds.min.toArray(), bounds.max.toArray()],
      triangles: (source.geometry.index?.count ?? source.geometry.attributes.position.count) / 3, sourceInstance: instance });
  }
  world.scene.traverseVisible(object => {
    if (object instanceof THREE.InstancedMesh) {
      for (let i = 0; i < object.count; i++) {
        const matrix = new THREE.Matrix4(); const tint = new THREE.Color(1, 1, 1);
        object.getMatrixAt(i, matrix);
        if (object.instanceColor) object.getColorAt(i, tint);
        const collection = object.userData.sourceCollections?.[i];
        if (!collection) throw new Error('Missing collection metadata on an instance');
        addMesh(object, matrix.premultiply(object.matrixWorld), tint, collection, i);
      }
    } else if (object instanceof THREE.Mesh) {
      addMesh(object, object.matrixWorld, new THREE.Color(1, 1, 1), object.userData.sourceCollection ?? 'Decorations', null);
    } else if (object instanceof THREE.PointLight || object instanceof THREE.DirectionalLight) {
      const copy = object.clone(false);
      copy.name = `Lighting_light_${lights.length}`;
      copy.position.copy(object.getWorldPosition(new THREE.Vector3()));
      if (copy instanceof THREE.DirectionalLight && object instanceof THREE.DirectionalLight) {
        copy.lookAt(object.target.getWorldPosition(new THREE.Vector3()));
        copy.target = new THREE.Object3D(); copy.target.position.set(0, 0, -1); copy.add(copy.target);
      }
      copy.userData = { sourceCollection: 'Lighting', sourceCastShadow: object.castShadow };
      lights.push({ name: copy.name, type: object.type, color: object.color.toArray(), intensity: object.intensity, position: copy.position.toArray() });
      scene.add(copy);
    } else if (object instanceof THREE.HemisphereLight) {
      omitted('HemisphereLight', 'No equivalent in glTF punctual lights; sky/ground ambient fill is not transferred.');
    } else if (object instanceof THREE.Points) {
      omitted('Points', 'Camera-sized snow particles and their animation are not surface geometry.', object.geometry.attributes.position.count);
    } else if (object instanceof THREE.Sprite) {
      omitted('Sprite', 'Camera-facing additive street-lamp halos have no direct glTF material equivalent.');
    }
  });
  const bindings = landmarks.points.map(point => {
    const candidates = objects.filter(o => new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().fromArray(o.matrix))
      .distanceTo(new THREE.Vector3(...point.world as [number, number, number])) < 1e-6);
    if (candidates.length !== 1) throw new Error(`Expected one geometry landmark for ${point.name}, found ${candidates.length}`);
    return { ...point, object: candidates[0].name, local: [0, 0, 0] };
  });
  try {
    const glb = await new GLTFExporter().parseAsync(scene, { binary: true, onlyVisible: true, maxTextureSize: 4096 });
    if (!(glb instanceof ArrayBuffer)) throw new Error('Expected binary glTF');
    const base64 = await new Promise<string>(resolve => {
      const reader = new FileReader(); reader.onload = () => resolve((reader.result as string).split(',')[1]);
      reader.readAsDataURL(new Blob([glb], { type: 'model/gltf-binary' }));
    });
    return { base64, manifest: {
      schemaVersion: 1, revision: SCENE_REVISION, units: 'metres', axes: 'Three.js/glTF Y up; Blender importer alone converts geometry to Z up',
      instancePolicy: 'Expanded ordinary nodes with shared geometry and material/color variants; no GPU-instancing extension dependency',
      objects, lights, landmarks: bindings, excluded, colliderCountNotExported: world.colliders.length,
      sourceColliders: world.colliders,
      limitations: ['MeshLambert paving uses a rough Standard material.', 'Fog, PMREM environment/reflections, hemisphere fill, ACES tone mapping, cached shadow filters and additive/depth-write behavior are renderer-specific.', 'No artistic lighting changes; supported punctual lights retain source intensity and color.'],
    } };
  } finally { owned.forEach(m => m.dispose()); }
}

Object.assign(window, { __blender: { capture, exportScene } });
