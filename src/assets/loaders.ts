import { LoadingManager, type WebGLRenderer } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import basisJS from 'three/examples/jsm/libs/basis/basis_transcoder.js?url';
import basisWasm from 'three/examples/jsm/libs/basis/basis_transcoder.wasm?url';

// Vite emits hashed URLs for both decoder files. Keep one worker pool per world.
export function createLoaders(renderer: WebGLRenderer) {
  const manager = new LoadingManager();
  manager.setURLModifier(url => {
    if (url === 'basis/basis_transcoder.js') return basisJS;
    if (url === 'basis/basis_transcoder.wasm') return basisWasm;
    return url;
  });
  const ktx = new KTX2Loader(manager).setTranscoderPath('basis/').setWorkerLimit(2).detectSupport(renderer);
  const gltf = new GLTFLoader(manager).setKTX2Loader(ktx);
  return {
    gltf, ktx, clone,
    dispose() {
      manager.abort();
      if (ktx.transcoderPending) void ktx.transcoderPending.then(() => ktx.dispose(), () => ktx.dispose());
    },
  };
}
