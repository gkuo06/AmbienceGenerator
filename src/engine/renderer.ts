import { resolution, type Graphics } from './graphics';
import { ACESFilmicToneMapping, PCFShadowMap, SRGBColorSpace, WebGLRenderer, type PerspectiveCamera } from 'three';

export type Quality = Graphics | 'battery';

export function createRenderer(canvas: HTMLCanvasElement) {
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'default' });
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  return renderer;
}

export function resizeRenderer(renderer: WebGLRenderer, camera: PerspectiveCamera, quality: Quality, budget?: number) {
  if (budget) {
    const { ratio } = resolution(innerWidth,innerHeight,devicePixelRatio,budget);
    renderer.setDrawingBufferSize(innerWidth,innerHeight,ratio);
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    return;
  }
  const ratio = quality === 'high' ? Math.min(devicePixelRatio, 1.75)
    : quality === 'battery' ? .8 : Math.min(devicePixelRatio, 1.25, 1920 / innerWidth);
  renderer.setPixelRatio(ratio);
  renderer.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
}
