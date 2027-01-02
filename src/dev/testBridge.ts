import type { PerspectiveCamera, WebGLRenderer, Scene } from 'three';
import { Vector2 } from 'three';
import { cameraRecord } from '../engine/camera';
import { fireplaceProbe } from './fireplaceProbe';
import type { FirstPersonController } from '../engine/controller';
import type { Walker, Collider } from '../engine/physics';
import type { Mode } from '../engine/scheduler';
import type { AssetLibrary } from '../assets/library';
import type { Seat, Vec3 } from '../world/config';

interface TestContext {
  assets: AssetLibrary;
  revision: string;
  hearth(): unknown;
  runtime(): unknown;
  scene: Scene;
  camera: PerspectiveCamera;
  renderer: WebGLRenderer;
  controller: FirstPersonController;
  walker: Walker;
  canvas: HTMLCanvasElement;
  seats: Seat[];
  colliders: Collider[];
  updateNearby(): void;
  capture(): string;
  state(): { mode: Mode; nearby: Seat | null; currentSeat: Seat | null; quality: string; reducedMotion: boolean; fps: number };
}

/** Only installed on the explicit localhost test URL. Routes use real collision and gravity. */
export function installTestBridge(ctx: TestContext) {
  const { renderer, camera, controller, walker, canvas, seats, colliders, updateNearby } = ctx;
  const context = renderer.getContext();
  const rendererInfo = context.getExtension('WEBGL_debug_renderer_info');
  const gpu = rendererInfo ? context.getParameter(rendererInfo.UNMASKED_RENDERER_WEBGL) : 'unavailable';
  Object.assign(window, { __world: {
    snapshot() {
      const { mode, nearby, currentSeat, quality, reducedMotion, fps } = ctx.state();
      return {
        mode, position: [...walker.position], camera: camera.position.toArray(), yaw: controller.yaw, pitch: controller.pitch,
        velocity: [...walker.velocity], keys: [...controller.keys], active: controller.active, seat: currentSeat?.id ?? null,
        nearby: nearby?.id ?? null, colliding: walker.overlaps(...walker.position)?.label ?? null,
        calls: renderer.info.render.calls, triangles: renderer.info.render.triangles, fps, reducedMotion, quality,
        pixelRatio: renderer.getPixelRatio(), pointerLocked: document.pointerLockElement === canvas, gpu,
      };
    },
    seats, colliders, assets: ctx.assets, scene: ctx.scene,
    hearth: ctx.hearth, runtime: ctx.runtime,
    fireplace: () => fireplaceProbe(ctx.scene, camera, renderer),
    // Diagnostic pose after sitting. The seat table stays immutable.
    fixed(eye: number[], target: [number,number,number]) {
      if (ctx.state().mode !== 'seated') throw Error('Requires a settled seat');
      camera.position.fromArray(eye);
      camera.lookAt(...target);
      camera.updateMatrixWorld(true);
      return cameraRecord(camera,renderer,ctx.revision);
    },
    inspect(eye: number[] | number, target: [number,number,number]) {
      const original = camera.clone();
      try {
        if (typeof eye === 'number') {
          const seat = seats.find(s => s.id === 'D')!;
          const seated = original.clone();
          seated.position.fromArray(seat.camera);
          seated.lookAt(...seat.target);
          camera.position.lerp(seated.position, eye);
          camera.quaternion.slerp(seated.quaternion, eye);
        } else {
          camera.position.fromArray(eye);
          camera.lookAt(...target);
        }
        return {png: ctx.capture(), camera: cameraRecord(camera, renderer, ctx.revision)};
      } finally { camera.copy(original); camera.updateMatrixWorld(true); ctx.capture(); }
    },
    reference(width: number, height: number) {
      if(!Number.isInteger(width)||!Number.isInteger(height)||width<320||height<240||width>3840||height>2160)
        throw new RangeError('Reference dimensions outside the supported range');
      const size=renderer.getSize(new Vector2()),ratio=renderer.getPixelRatio(),aspect=camera.aspect;
      try {
        renderer.setPixelRatio(1);renderer.setSize(width,height,false);camera.aspect=width/height;camera.updateProjectionMatrix();
        const png=ctx.capture();
        return {png,camera:cameraRecord(camera,renderer,ctx.revision,ctx.state().currentSeat??undefined),
          scene:fireplaceProbe(ctx.scene,camera,renderer)};
      } finally {
        renderer.setPixelRatio(ratio);renderer.setSize(size.x,size.y,false);camera.aspect=aspect;camera.updateProjectionMatrix();
      }
    },
    face: (yaw: number, pitch = 0) => { controller.yaw = yaw; controller.pitch = pitch; },
    /** Advance the production physics over a route at a fixed timestep; never teleport. */
    walkRoute: (route: Vec3[]) => {
      const results = [];
      for (const goal of route) {
        let steps = 0;
        while (Math.hypot(goal[0] - walker.position[0], goal[2] - walker.position[2]) > .055 && steps < 2400) {
          const dx = goal[0] - walker.position[0], dz = goal[2] - walker.position[2];
          controller.yaw = Math.atan2(-dx, -dz); walker.update(1 / 120, 1, 0, controller.yaw); steps++;
        }
        walker.stop(); results.push({ goal, position: [...walker.position], steps, reached: steps < 2400 && Math.abs(goal[1] - walker.position[1]) < .15 });
        if (steps === 2400) break;
      }
      controller.update(0); updateNearby(); return results;
    },
  } });
  return () => Reflect.deleteProperty(window, '__world');
}
