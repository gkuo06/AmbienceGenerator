import { Delivery, deadline, mark } from './delivery';
import {
  LinearSRGBColorSpace, MeshStandardMaterial, NoColorSpace, RepeatWrapping, SRGBColorSpace,
  TextureLoader, type ColorRepresentation, type Object3D, type Texture, type WebGLRenderer,
} from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { Resources } from './resources';

type Pair = readonly [number, number];
export type Scale = { surfaceMetres: Pair; tileMetres: Pair };
type MapRole = 'map' | 'emissiveMap' | 'normalMap' | 'roughnessMap' | 'metalnessMap' | 'aoMap' | 'lightMap';
export type Surface = {
  maps?: Partial<Record<MapRole, string>>;
  scale?: Scale;
  color?: ColorRepresentation;
  roughness?: number;
  metalness?: number;
  lightMapIntensity?: number;
};

export function textureRepeat({ surfaceMetres, tileMetres }: Scale): Pair {
  if (![...surfaceMetres, ...tileMetres].every(n => Number.isFinite(n) && n > 0)) {
    throw new RangeError('Texture dimensions must be positive metres');
  }
  return [surfaceMetres[0] / tileMetres[0], surfaceMetres[1] / tileMetres[1]];
}

function cached<T>(cache: Map<string, Promise<T>>, key: string, load: () => Promise<T>) {
  let pending = cache.get(key);
  if (!pending) {
    pending = load().catch(error => { cache.delete(key); throw error; });
    cache.set(key, pending);
  }
  return pending;
}

/** One owner per world. Models are independent hierarchies sharing read-only GPU assets.
 * Authored colliders stay in the world builder and never depend on loading a model. */
export class AssetLibrary {
  private resources = new Resources();
  private models = new Map<string, Promise<GLTF>>();
  private sources = new Map<string, Promise<Texture>>();
  private textures = new Map<string, Promise<Texture>>();
  private instances = new Set<Object3D>();
  private images = new TextureLoader();
  private loaders?: Promise<ReturnType<typeof import('./loaders').createLoaders>>;
  private disposed = false;

  constructor(private renderer: WebGLRenderer, readonly delivery?: Delivery) {}

  private request<T>(url: string, decode: (bytes: ArrayBuffer) => Promise<T>) {
    const detail = /\.ktx2$/.test(url);
    const priority = url.endsWith('.glb') ? 100 : detail ? 10 : 50;
    return this.delivery!.run(url, { zone: url.startsWith('/assets/west/') ? 'espresso' : 'fireside', priority, retries: detail ? 0 : 1 }, parent =>
      deadline(parent, async signal => {
        const response = await fetch(url, { signal, priority: priority === 100 ? 'high' : detail ? 'low' : 'auto' });
        if (!response.ok) throw Error(url + ' HTTP ' + response.status);
        const bytes = await response.arrayBuffer();
        signal.throwIfAborted();
        const name = url.split('/').pop()!;
        mark('decode:' + name);
        const value = await decode(bytes);
        mark('decoded:' + name);
        return value;
      }));
  }

  // Only for an exclusive sampler after all of its material slots have moved.
  retire(url: string, texture: Texture) {
    this.delivery?.forget(url);
    this.sources.delete(url);
    this.textures.delete(JSON.stringify([url, texture.colorSpace, null]));
    this.resources.release(texture);
  }

  private check() {
    if (this.disposed) {
      // An image decode or parse may finish after teardown.
      this.resources.dispose();
      throw new Error('Asset library disposed');
    }
  }

  private formats() {
    this.check();
    return this.loaders ??= import('./loaders').then(({ createLoaders }) => createLoaders(this.renderer));
  }

  supportsBlocks() {
    return ['EXT_texture_compression_bptc', 'WEBGL_compressed_texture_astc', 'WEBGL_compressed_texture_s3tc',
      'WEBGL_compressed_texture_etc'].some(name => this.renderer.extensions.has(name));
  }

  async prepareCompressedTextures() {
    const { ktx } = await this.formats();
    this.check();
    await ktx.init();
    this.check();
  }

  async loadModel(url: string) {
    const { gltf, clone } = await this.formats();
    this.check();
    const model = await cached(this.models, url, async () => {
      const result = this.delivery
        ? await this.request(url, async bytes => {
            const data = await gltf.parseAsync(bytes, url.slice(0, url.lastIndexOf('/') + 1));
            // A parse may complete after cancellation.
            data.scenes.forEach(scene => this.resources.collect(scene));
            this.check();
            return data;
          })
        : await gltf.loadAsync(url);
      if (!this.delivery) result.scenes.forEach(scene => this.resources.collect(scene));
      this.check();
      return result;
    });
    this.check();
    const root = clone(model.scene);
    this.instances.add(root);
    return root;
  }

  release(root: Object3D) {
    if (!this.instances.delete(root)) return;
    root.removeFromParent();
    const local = new Resources();
    local.collect(root, true);
    local.dispose();
  }

  async texture(url: string, role: MapRole, scale?: Scale) {
    this.check();
    const baked = role === 'lightMap';
    const space = role === 'map' || role === 'emissiveMap' ? SRGBColorSpace : baked ? LinearSRGBColorSpace : NoColorSpace;
    const repeat = scale && !baked ? textureRepeat(scale) : null;
    return cached(this.textures, JSON.stringify([url, space, repeat]), async () => {
      const source = await cached(this.sources, url, async () => {
        if (this.delivery) {
          return this.request<Texture>(url, async bytes => {
            let image: Texture;
            if (url.endsWith('.ktx2')) {
              const { ktx } = await this.formats();
              this.check();
              image = await new Promise<Texture>((resolve,reject) => ktx.parse(bytes,resolve,reject));
            } else {
              const local = URL.createObjectURL(new Blob([bytes]));
              try { image = await this.images.loadAsync(local); }
              finally { URL.revokeObjectURL(local); }
            }
            // Only cloned samplers are submitted. A retired CPU source can be collected.
            if (this.disposed) { image.dispose(); this.check(); }
            return image;
          });
        }
        const loader = /\.ktx2(?:[?#]|$)/i.test(url) ? (await this.formats()).ktx : this.images;
        this.check();
        const image = await loader.loadAsync(url);
        this.resources.add(image);
        this.check();
        return image;
      });
      this.check();
      // Each sampler has its own transform, UV set and transfer function.
      const texture = source.clone();
      if (this.delivery) texture.userData.sourceURL = url;
      texture.colorSpace = space;
      texture.channel = baked ? 1 : 0;
      texture.flipY = false; // glTF UV orientation
      if (repeat) {
        texture.wrapS = texture.wrapT = RepeatWrapping;
        texture.repeat.set(...repeat);
      }
      texture.needsUpdate = true;
      this.resources.add(texture);
      return texture;
    });
  }

  async material({ maps = {}, scale, color = 0xffffff, roughness = 1, metalness, lightMapIntensity = 1 }: Surface) {
    const entries = await Promise.all((Object.keys(maps) as MapRole[]).map(async role =>
      [role, await this.texture(maps[role]!, role, scale)] as const));
    this.check();
    const material = new MeshStandardMaterial({
      ...Object.fromEntries(entries), color, roughness, metalness: metalness ?? (maps.metalnessMap ? 1 : 0),
      emissive: maps.emissiveMap ? 0xffffff : 0, lightMapIntensity,
    });
    this.resources.add(material);
    return material;
  }

  dispose(scene?: Object3D) {
    if (this.disposed) return;
    this.disposed = true;
    this.delivery?.dispose();
    this.instances.forEach(root => this.release(root));
    if (scene) this.resources.collect(scene);
    this.resources.dispose();
    this.models.clear();
    this.sources.clear();
    this.textures.clear();
    void this.loaders?.then(loaders => loaders.dispose(), () => {});
  }
}
