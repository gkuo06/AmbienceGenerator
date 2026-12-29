import { PerspectiveCamera, Quaternion, Vector3, type WebGLRenderer } from 'three';

export type Point = [number, number, number];
export interface CameraPose { id: string; name: string; camera: Point; target: Point }

export function createCamera() {
  return new PerspectiveCamera(67, window.innerWidth / window.innerHeight, .055, 90);
}

// One pose path for sitting, offline export and reference captures.
export function applyPose(camera: PerspectiveCamera, pose: CameraPose) {
  camera.position.fromArray(pose.camera);
  camera.lookAt(...pose.target);
  camera.updateMatrixWorld(true);
}

export function cameraRecord(camera: PerspectiveCamera, renderer: WebGLRenderer, sceneRevision: string, pose?: CameraPose, id = 'live') {
  camera.updateWorldMatrix(true, false);
  camera.updateProjectionMatrix();
  const position = camera.getWorldPosition(new Vector3());
  const rotation = camera.getWorldQuaternion(new Quaternion());
  const direction = camera.getWorldDirection(new Vector3());
  const target = pose ? new Vector3(...pose.target) : position.clone().add(direction);
  const { width, height } = renderer.domElement;
  return {
    id: pose?.id ?? id, sceneRevision, position: position.toArray(),
    quaternion: rotation.toArray(), target: target.toArray(),
    up: camera.up.toArray(), worldUp: new Vector3(0, 1, 0).applyQuaternion(rotation).toArray(),
    worldMatrix: camera.matrixWorld.toArray(), projectionMatrix: camera.projectionMatrix.toArray(),
    verticalFov: camera.fov, aspect: camera.aspect, resolution: { width, height },
    near: camera.near, far: camera.far, zoom: camera.zoom, exposure: renderer.toneMappingExposure,
  };
}

export function exportCameras(camera: PerspectiveCamera, renderer: WebGLRenderer, revision: string, seats: CameraPose[]) {
  const copy = camera.clone();
  return {
    schemaVersion: 1, sceneRevision: revision, units: 'metres', axes: 'Y up, camera looks down local -Z',
    matrixOrder: 'column-major', quaternionOrder: 'xyzw', fovUnits: 'degrees',
    views: seats.map(seat => {
      applyPose(copy, seat);
      return { ...cameraRecord(copy, renderer, revision, seat), name: seat.name };
    }),
  };
}
