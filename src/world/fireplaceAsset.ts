import { Box3, InstancedMesh, Mesh, Texture, type Object3D, type Scene } from 'three';
import type { AssetLibrary } from '../assets/library';

/** Compact only the labelled instances, keeping all unrelated global batches intact.
 * The saved arrays also make fallback restoration lossless. Colliders are independent. */
export function fireplaceVisibility(scene: Scene) {
  return collectionVisibility(scene, 'Fireplace');
}

export function collectionVisibility(scene: Scene, target: 'Fireplace' | 'HearthStudy' | 'FiresideProps' | 'WestOriginal') {
  const batches: { mesh: InstancedMesh; matrices: Float32Array; colors?: Float32Array; labels: string[]; keep: number[] }[] = [];
  const standalone: { object: Object3D; visible: boolean }[] = [];
  let removed = 0;
  scene.traverse(object => {
    if (object instanceof InstancedMesh) {
      const labels = object.userData.sourceCollections as string[] | undefined;
      if (!labels?.includes(target)) return;
      const keep = labels.flatMap((label, i) => label === target ? [] : [i]);
      removed += labels.length - keep.length;
      batches.push({ mesh: object, matrices: new Float32Array(object.instanceMatrix.array),
        colors: object.instanceColor ? new Float32Array(object.instanceColor.array) : undefined, labels: labels.slice(), keep });
    } else if (object.userData.sourceCollection === target && !object.userData.keepWithFireplace) {
      standalone.push({ object, visible: object.visible });
      if (object instanceof Mesh) removed++;
    }
  });
  let visible = true;
  return {
    removed,
    set(enabled: boolean) {
      if (enabled === visible) return;
      for (const { mesh, matrices, colors, labels, keep } of batches) {
        const indices = enabled ? labels.map((_, i) => i) : keep;
        for (const [target, source] of indices.entries()) {
          (mesh.instanceMatrix.array as Float32Array).set(matrices.subarray(source * 16, source * 16 + 16), target * 16);
          if (colors && mesh.instanceColor) (mesh.instanceColor.array as Float32Array).set(colors.subarray(source * 3, source * 3 + 3), target * 3);
        }
        mesh.count = indices.length;
        mesh.userData.sourceCollections = indices.map(i => labels[i]);
        mesh.instanceMatrix.needsUpdate = true;
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
        mesh.computeBoundingBox(); mesh.computeBoundingSphere();
      }
      standalone.forEach(({ object, visible: original }) => { object.visible = enabled && original; });
      visible = enabled;
    },
  };
}

export function modelMetrics(root: Object3D) {
  const textures = new Set<Texture>(), geometries = new Set<string>(), materials = new Set<string>();
  let meshes = 0, triangles = 0;
  root.traverse(object => {
    if (!(object instanceof Mesh)) return;
    meshes++;
    geometries.add(object.geometry.uuid);
    triangles += (object.geometry.index?.count ?? object.geometry.attributes.position.count) / 3 * (object instanceof InstancedMesh ? object.count : 1);
    for (const material of Array.isArray(object.material) ? object.material : [object.material]) {
      materials.add(material.uuid);
      for (const value of Object.values(material)) if (value instanceof Texture) textures.add(value);
    }
  });
  const allocations = new Map<string, number>();
  const maps = [...textures].map(texture => {
    const image = texture.image as { width?: number; height?: number } | undefined;
    const width = image?.width ?? 0, height = image?.height ?? 0;
    const key=[texture.source.uuid,texture.wrapS,texture.wrapT,texture.minFilter,texture.magFilter,texture.anisotropy,
      texture.format,texture.type,texture.generateMipmaps,texture.premultiplyAlpha,texture.flipY,texture.unpackAlignment,texture.colorSpace].join('/');
    const blocks = 'isCompressedTexture' in texture && texture.mipmaps?.length;
    const estimatedBytes = blocks ? texture.mipmaps!.reduce((n, level) => n + ('data' in level ? level.data.byteLength : 0), 0)
      : Math.ceil(width * height * 4 * (texture.generateMipmaps ? 4 / 3 : 1));
    allocations.set(key,estimatedBytes);
    return { name: texture.name, width, height, colorSpace: texture.colorSpace, format: texture.format,
      levels: blocks || (texture.generateMipmaps ? 1 + Math.floor(Math.log2(Math.max(width, height))) : 1), estimatedBytes };
  });
  return { meshes, triangles, geometries: geometries.size, materials: materials.size, textures: maps.length,
    estimatedAllocations: allocations.size,
    estimatedTextureBytes: [...allocations.values()].reduce((n, bytes) => n + bytes, 0),
    textureEstimate: 'Block payloads or RGBA8 plus mip overhead, deduplicated by shared image source and upload/sampler state. Excludes driver allocations and render targets.', maps };
}

export function authoredFireplace(scene: Scene, assets: Pick<AssetLibrary, 'loadModel' | 'release'>,
  enabled: boolean, changed: (authored: boolean) => void, url = '/assets/fireplace/fireplace-v1.glb') {
  const fallback = fireplaceVisibility(scene);
  let disposed = false, model: Object3D | undefined;
  let state: 'original' | 'loading' | 'authored' | 'fallback' = enabled ? 'loading' : 'original';
  let error: string | null = null;
  const ready = enabled ? assets.loadModel(url).then(root => {
    if (disposed) { assets.release(root); return; }
    const metrics = modelMetrics(root);
    const bounds = new Box3().setFromObject(root);
    // Refuse a misplaced or accidentally full-world export before hiding the fallback.
    if (!metrics.meshes || !Number.isFinite(metrics.triangles) || bounds.isEmpty()
      || bounds.min.x < -1.60 || bounds.max.x > 1.60 || bounds.min.y < -.025 || bounds.max.y > 3.04
      || bounds.min.z < -6.12 || bounds.max.z > -4.98) {
      assets.release(root);
      throw new Error('Authored fireplace has invalid geometry or world-space bounds');
    }
    root.name = 'Authored_Fireplace';
    root.traverse(object => {
      if (object instanceof Mesh) { object.castShadow = true; object.receiveShadow = true; }
    });
    scene.add(root); model = root;
    fallback.set(false); changed(true); state = 'authored';
  }).catch(reason => {
    if (disposed) return;
    state = 'fallback'; error = reason instanceof Error ? reason.message : String(reason);
    fallback.set(true); changed(false);
    console.warn('Using the original fireplace because the authored asset could not load.', error);
  }) : Promise.resolve();
  return {
    ready,
    snapshot: () => ({ state, error, url: enabled ? url : null, removedOriginalMeshes: state === 'authored' ? fallback.removed : 0,
      metrics: model ? modelMetrics(model) : null }),
    dispose() {
      if (disposed) return;
      disposed = true;
      if (model) { assets.release(model); model = undefined; }
      fallback.set(true);
    },
  };
}
