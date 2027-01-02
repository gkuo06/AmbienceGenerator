import { Material, Mesh, Texture, type Scene, type WebGLRenderer } from 'three';
import { type AssetLibrary } from './library';
import { deadline, mark } from './delivery';

export const westPath = '/assets/west/v1/';
export const entry = '/assets/hearth/phase2b3f/v1/';

const detail = [
  ['salon', 'map'], ['merino', 'map'], ['oak', 'map'], ['normal', 'normalMap'], ['finish', 'roughnessMap'],
] as const;

function slots(scene: Scene, url: string) {
  const materials = new Set<Material>();
  scene.traverse(node => {
    if (node instanceof Mesh) for (const m of [node.material].flat()) materials.add(m);
  });
  const result: { material: Material; key: string; texture: Texture }[] = [];
  for (const material of materials) {
    for (const [key, texture] of Object.entries(material)) {
      if (texture instanceof Texture && texture.userData.sourceURL === url) result.push({material,key,texture});
    }
  }
  return result;
}

/** Keep UVs, lighting, maps and shader permutations fixed. Only the texel
 * density changes. One upload per animation frame, shared across all receivers. */
export async function refine(scene: Scene, library: AssetLibrary, renderer: WebGLRenderer, counter?: string) {
  const queue = library.delivery!;
  const signal = queue.signal;
  let blocks = library.supportsBlocks();
  if (blocks) {
    try {
      mark('basis');
      await queue.run('basis', {zone:'fireside', priority:20}, sig =>
        deadline(sig, () => library.prepareCompressedTextures()));
      mark('basisReady');
    } catch { blocks = false; }
  }
  const plates = detail.map(([name,role]) => ({
    name,role,url:entry+name+'.webp',blocks,
    path:'/assets/hearth/' + (name === 'merino' || name === 'salon' ? 'phase2b3e' : 'phase2b3d1') + '/v1/' + name,
  }));
  const west = counter && counter !== 'compact' ? (['fond','grain'] as const).map(name => ({
    name,role:name==='fond'?'map' as const:'normalMap' as const,
    url:westPath+'entry-'+name+'.webp',path:westPath+name,blocks:blocks && counter !== 'webp',
  })) : [];
  const all = [...plates,...west];
  let upload = Promise.resolve();
  const outcomes = await Promise.all(all.map(async ({name,role,url,path,blocks}) => {
    const uses = slots(scene,url);
    if (!uses.length) return 'absent';
    let next: Texture | undefined;
    if (blocks) {
      try {
        const compressed = await library.texture(path+'.ktx2',role);
        if ('isCompressedTexture' in compressed && compressed.mipmaps?.length) next = compressed;
      } catch { /* Retry this plate using the approved WebP. */ }
    }
    try {
      const fresh = next ?? await library.texture(path+'.webp',role);
      const old = uses[0].texture;
      fresh.name = old.name;
      fresh.anisotropy = old.anisotropy;
      fresh.wrapS = old.wrapS;
      fresh.wrapT = old.wrapT;
      fresh.repeat.copy(old.repeat);
      fresh.needsUpdate = true;
      const swap = upload.then(async () => {
        signal.throwIfAborted();
        await new Promise<void>(resolve => requestAnimationFrame(() => resolve()));
        signal.throwIfAborted();
        if (renderer.getContext().isContextLost()) throw Error('Graphics connection lost');
        mark('upload:' + name);
        renderer.initTexture(fresh);
        for (const {material,key} of uses) Reflect.set(material,key,fresh);
        library.retire(url,old);
        mark('uploaded:' + name);
      });
      upload = swap.catch(() => {});
      await swap;
      return next ? 'ktx2' : 'webp';
    } catch (error) {
      if (!signal.aborted) console.warn('Keeping compact finish',name,error);
      return 'compact';
    }
  }));
  return Object.fromEntries(all.map(({name},i)=>[name,outcomes[i]]));
}
