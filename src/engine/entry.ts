import { Group, InstancedMesh, type Camera, type Scene, type WebGLRenderer } from 'three';
import { mark, deadline, type Delivery } from '../assets/delivery';

export function frame() { return new Promise<void>(resolve => requestAnimationFrame(() => resolve())); }

/** Compile the renderable set with the final lighting and environment. Keep
 * the real scene hierarchy intact. Exclude invisible fallbacks and empty draws. */
export async function prepare(renderer: WebGLRenderer, scene: Scene, camera: Camera, delivery: Delivery) {
  const visible = new Group();
  scene.traverseVisible(object => {
    if (object instanceof InstancedMesh && !object.count) return;
    if ('material' in object) visible.children.push(object);
  });
  mark('shaders');
  if (renderer.extensions.has('KHR_parallel_shader_compile')) {
    await deadline(delivery.signal, () => renderer.compileAsync(visible,camera,scene),45000);
  } else renderer.compile(visible,camera,scene);
  mark('shadersReady');
  scene.updateMatrixWorld(true);
  // Static transforms are complete. Flame, vapour and snow animate through
  // uniforms / vertex buffers. Camera and shadow cameras remain independent.
  scene.matrixWorldAutoUpdate = false;
}

export function reveal(reduced: boolean) {
  clearTimeout(Reflect.get(window,'entranceTimeout'));
  const button = document.querySelector<HTMLButtonElement>('#explore')!;
  button.innerHTML = 'Come inside <span aria-hidden="true">↗</span>';
  button.disabled = false;
  const root = document.documentElement;
  const done = () => {
    document.getElementById('entrance')?.remove();
    root.classList.remove('revealing');
  };
  if (!reduced) {
    root.classList.add('revealing');
    // Cleanup only. Input and detail downloads are already enabled.
    setTimeout(done,500);
  } else done();
  root.classList.remove('preparing');
  document.getElementById('error-panel')!.hidden = true;
  mark('interactive');
}
