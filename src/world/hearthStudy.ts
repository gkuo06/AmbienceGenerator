import { entry } from '../assets/finishes';
import { Box3, Color, LinearFilter, Mesh, MeshBasicMaterial, MeshStandardMaterial, type Object3D, type Scene, type Texture } from 'three';
import type { AssetLibrary } from '../assets/library';
import { collectionVisibility, modelMetrics } from './fireplaceAsset';

export type Hearth = 'original' | 'geometry' | 'baked' | 'optimized' | 'chair' | 'expanded' | 'fireside' | 'still' | 'progressive';
export function hearthMode(value: string | null): Hearth {
  return value === 'geometry' || value === 'baked' || value === 'optimized' || value === 'expanded' || value === 'fireside' || value === 'still' || value === 'progressive' ? value : 'original';
}

const folder = '/assets/hearth/phase2b3d/v2/';
const bounds = {
  Fauteuil: [1, .015, -4.24, 2.47, 1.12, -2.72],
  Rayon: [1.68, -.01, -6.07, 3.46, 3.015, -5.37],
} as const;

function checkModel(root: Object3D) {
  const metrics = modelMetrics(root);
  if (metrics.meshes !== 2 || metrics.materials !== 1 || !Number.isFinite(metrics.triangles)
    || metrics.triangles < 5000 || metrics.triangles > 40000) throw new Error('Unexpected salon inventory');
  return (['Fauteuil', 'Rayon'] as const).map(name => {
    const mesh = root.getObjectByName(name);
    if (!(mesh instanceof Mesh) || !(mesh.material instanceof MeshStandardMaterial)
      || !mesh.geometry.hasAttribute('uv1') || !mesh.geometry.hasAttribute('uv')
      || !mesh.material.map || !mesh.material.emissiveMap || !mesh.material.normalMap || !mesh.material.roughnessMap || !mesh.material.metalnessMap) {
      throw new Error('Incomplete salon geometry or PBR textures');
    }
    const box = new Box3().setFromObject(mesh);
    const [x, y, z, X, Y, Z] = bounds[name];
    if (!(box.min.x >= x && box.min.y >= y && box.min.z >= z && box.max.x <= X && box.max.y <= Y
      && box.max.z <= Z && box.max.x - box.min.x > .8 && box.max.y - box.min.y > .9)) {
      throw new Error('Misplaced ' + name);
    }
    return mesh;
  });
}

function applyIrradiance(base: MeshStandardMaterial, map: Texture, loden = false) {
  const material = base.clone();
  material.lightMap = map;
  material.lightMapIntensity = 2;
  // Replace hemisphere diffuse locally. Alpha occludes diffuse IBL. Direct light (including
  // fire), specular reflections, shadows and the rest of the room retain the standard shader.
  material.onBeforeCompile = shader => {
    // The left half of UV0 is cloth. Keep the feet, brass and welting in their original colors.
    if (loden) shader.fragmentShader = shader.fragmentShader.replace('#include <map_fragment>',
      '#include <map_fragment>\nif (vMapUv.x < 0.5) diffuseColor.rgb *= vec3(0.5213, 0.7059, 0.6071);');
    shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_maps>', [
      'irradiance = vec3(0.0);',
      '#include <lights_fragment_maps>',
      'iblIrradiance *= lightMapTexel.a;',
    ].join('\n'));
  };
  material.customProgramCacheKey = () => loden ? 'salon-loden-v1' : 'salon-indirect-v1';
  return material;
}

type Library = Pick<AssetLibrary, 'loadModel' | 'release' | 'texture'> &
  Partial<Pick<AssetLibrary, 'delivery' | 'prepareCompressedTextures' | 'supportsBlocks'>>;
const compact = '/assets/hearth/phase2b3d1/v1/';
const extra = compact + 'extension/';

async function surfaces(assets: Library) {
  const start = performance.now();
  if (assets.delivery) {
    const [map,normalMap,roughnessMap] = await Promise.all([
      assets.texture(entry+'oak.webp','map'), assets.texture(entry+'normal.webp','normalMap'),
      assets.texture(entry+'finish.webp','roughnessMap'),
    ]);
    return { map, normalMap, roughnessMap, metrics: {codec:'entry', decoderMs:0, surfacesMs:performance.now()-start} };
  }
  let decoderMs = 0;
  let reason: string | undefined;
  const fetch = async (ext: 'webp' | 'ktx2') => {
    const results = await Promise.allSettled([
      assets.texture(compact + 'oak.' + ext, 'map'),
      assets.texture(compact + 'normal.' + ext, 'normalMap'),
      assets.texture(compact + 'finish.' + ext, 'roughnessMap'),
    ]);
    return results.map(r => {
      if (r.status === 'rejected') throw r.reason;
      if (ext === 'ktx2' && (!r.value.mipmaps?.length || !('isCompressedTexture' in r.value))) {
        throw new Error('Expected a block-compressed mip chain');
      }
      return r.value;
    });
  };
  let maps: Texture[] | undefined;
  if (assets.supportsBlocks?.()) {
    try {
      await assets.prepareCompressedTextures!();
      decoderMs = performance.now() - start;
      maps = await fetch('ktx2');
    } catch (e) {
      reason = String(e);
    }
  } else reason = 'No matching GPU compression extension';
  const [map, normalMap, roughnessMap] = maps ?? await fetch('webp');
  return { map, normalMap, roughnessMap, metrics: { codec: maps ? 'ktx2' : 'webp', reason, decoderMs,
    surfacesMs: performance.now() - start } };
}

// The atlas carries irradiance AND visibility. A bilinear base level stays inside the
// three-pixel dilation at grazing angles. Contact masks use conventional mip filtering.
function isolated(t: Texture) {
  t.generateMipmaps = false;
  t.minFilter = LinearFilter;
  return t;
}

function receiver(mask: Texture) {
  return new MeshBasicMaterial({ alphaMap: mask, color: 0x130c07, transparent: true,
    depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1 });
}

function checked<T>(result: PromiseSettledResult<T>) {
  if (result.status === 'rejected') throw result.reason;
  return result.value;
}

/** Load only the opt-in delta. Publish the two replacements as a unit, after the fireplace
 * has compacted its own instances. Unwind in reverse order when the world closes. */
export function hearthStudy(scene: Scene, assets: Library, mode: Hearth, fireplaceReady: Promise<void>,
  contact: Mesh, refreshShadows: () => void) {
  let state: Hearth | 'loading' | 'fallback' = mode === 'original' ? mode : 'loading';
  let error: string | null = null;
  let disposed = false;
  let fallback: ReturnType<typeof collectionVisibility> | undefined;
  let root: Object3D | undefined;
  let lit: MeshStandardMaterial | undefined;
  let shadow: MeshBasicMaterial | undefined;
  const originalShadow = contact.material;
  const secondary = scene.getObjectByName('FenContact');
  const prior = secondary instanceof Mesh ? secondary.material : undefined;
  let extension: Object3D | undefined;
  const local = new Set<MeshStandardMaterial | MeshBasicMaterial>();
  let loading: Record<string, unknown> | undefined;
  const started = performance.now();

  function restore() {
    if (extension) assets.release(extension);
    extension = undefined;
    if (root) assets.release(root);
    if (secondary instanceof Mesh && prior) secondary.material = prior;
    local.forEach(m => m.dispose());
    local.clear();
    root = undefined;
    fallback?.set(true);
    if (shadow) contact.material = originalShadow;
    shadow?.dispose();
    lit?.dispose();
    shadow = lit = undefined;
  }

  async function optimized() {
    const chair = mode === 'chair' || mode === 'expanded';
    const bay = mode === 'expanded';
    const [pair, east, plates, silk, indirect, mask, fen, leftMask, eastLight, fire] = await Promise.allSettled([
      assets.loadModel(compact + 'pair.glb'), bay ? assets.loadModel(extra + 'east.glb') : undefined,
      surfaces(assets), assets.texture(compact + 'silk.webp', 'emissiveMap'),
      assets.texture(compact + 'lighting/indirect.png', 'lightMap'), assets.texture(folder + 'contact.png', 'aoMap'),
      chair ? assets.texture(compact + 'lighting/fen.png', 'lightMap') : undefined,
      chair ? assets.texture(extra + 'fen-contact.png', 'aoMap') : undefined,
      bay ? assets.texture(extra + 'east.png', 'lightMap') : undefined, fireplaceReady,
    ] as const);
    // Acquire every fulfilled instance before throwing, so a late success is also released.
    if (pair.status === 'fulfilled') root = pair.value;
    if (east.status === 'fulfilled') extension = east.value;
    if (disposed) { restore(); return; }
    checked(fire);
    checked(east);
    const group = checked(pair);
    const { map, normalMap, roughnessMap, metrics } = checked(plates);
    const surface = new MeshStandardMaterial({ map, normalMap, roughnessMap, metalnessMap: roughnessMap,
      metalness: 1, roughness: 1, emissive: new Color(1, .90, .80), emissiveMap: checked(silk) });
    local.add(surface);
    lit = applyIrradiance(surface, isolated(checked(indirect)));
    group.traverse(o => { if (o instanceof Mesh) o.material = lit; });
    const [oat] = checkModel(group);
    const light = checked(fen), occlusion = checked(leftMask), right = checked(eastLight);
    if (chair) {
      if (!light || !occlusion || !(secondary instanceof Mesh)) throw new Error('Missing chair receiver');
      const mate = oat.clone();
      mate.name = 'Fen';
      // World-space oat vertices. Invert the oat placement, then apply the fen placement.
      mate.position.set(-1.73, 0, -3.45);
      mate.rotation.y = -1.06;
      mate.translateX(-1.73);
      mate.translateZ(3.45);
      mate.material = applyIrradiance(surface, isolated(light), true);
      local.add(mate.material);
      group.add(mate);
      const foot = receiver(occlusion);
      local.add(foot);
      secondary.material = foot;
    }
    if (bay) {
      const est = extension?.getObjectByName('Est');
      if (!right || !extension || !(est instanceof Mesh) || !est.geometry.hasAttribute('uv1')
        || !est.geometry.hasAttribute('uv')) throw new Error('Invalid east bay');
      const box = new Box3().setFromObject(est);
      if (!(box.min.x >= 3.36 && box.max.x <= 5.08 && box.min.z >= -6.07 && box.max.z <= -5.37
        && box.min.y >= -.01 && box.max.y <= 3.02 && box.max.y > 2.96)) throw new Error('East bay outside envelope');
      est.material = applyIrradiance(surface, isolated(right));
      local.add(est.material);
      group.add(extension);
    }
    group.traverse(o => { if (o instanceof Mesh) o.castShadow = o.receiveShadow = true; });
    fallback = collectionVisibility(scene, 'HearthStudy');
    if (!fallback.removed) throw new Error('Missing procedural replacements');
    shadow = receiver(checked(mask));
    contact.material = shadow;
    group.name = 'HearthStudy';
    fallback.set(false);
    scene.add(group);
    refreshShadows();
    state = mode;
    loading = { ...metrics, installMs: performance.now() - started };
  }

  async function install() {
    if (mode === 'optimized' || mode === 'chair' || mode === 'expanded') return optimized();
    // All promises settle before rollback, including late model clones after a failed image.
    const [model, light, mask] = await Promise.allSettled([
      assets.loadModel(folder + 'salon.glb'),
      mode === 'baked' ? assets.texture(folder + 'indirect.png', 'lightMap') : undefined,
      mode === 'baked' ? assets.texture(folder + 'contact.png', 'aoMap') : undefined,
      fireplaceReady,
    ] as const);
    if (model.status === 'rejected') throw model.reason;
    root = model.value;
    if (disposed) { restore(); return; }
    if (light.status === 'rejected') throw light.reason;
    if (mask.status === 'rejected') throw mask.reason;
    const meshes = checkModel(root);
    fallback = collectionVisibility(scene, 'HearthStudy');
    if (!fallback.removed) throw new Error('No matching original instances');
    if (light.value && mask.value) {
      lit = applyIrradiance(meshes[0].material, light.value);
      shadow = receiver(mask.value);
      contact.material = shadow;
    }
    for (const mesh of meshes) {
      if (lit) mesh.material = lit;
      mesh.castShadow = mesh.receiveShadow = true;
    }
    root.name = 'HearthStudy';
    fallback.set(false);
    scene.add(root);
    refreshShadows();
    state = mode;
  }

  const ready = mode === 'original' ? fireplaceReady : install().catch(reason => {
    restore();
    if (disposed) return;
    state = 'fallback';
    error = reason instanceof Error ? reason.message : String(reason);
    console.warn('Retaining the procedural chair and bookcase.', error);
  });
  return {
    ready,
    snapshot: () => ({ state, error, loading, removed: root ? fallback?.removed : 0, metrics: root ? modelMetrics(root) : null }),
    dispose() {
      if (disposed) return;
      disposed = true;
      restore();
    },
  };
}
