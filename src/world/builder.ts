import * as THREE from 'three';
import { boxCollider, type Collider } from '../engine/physics';

export type Collection = 'Architecture' | 'Fireplace' | 'Furniture' | 'Bookshelves' | 'Mezzanine' | 'Lighting' | 'Exterior' | 'Decorations' | 'HearthStudy' | 'FiresideProps' | 'WestOriginal';
type Batch = { geometry: THREE.BufferGeometry; material: THREE.Material; matrices: THREE.Matrix4[]; colors: THREE.Color[]; collections: Collection[] };

/** Small procedural parts share geometry/material and are emitted as instanced batches.
 * Books, balusters, table legs and wall mouldings cost a batch, not a draw per object.
 */
export class Builder {
  colliders: Collider[] = [];
  private batches = new Map<string, Batch>();
  private geometries = new Map<string, THREE.BufferGeometry>();
  private dummy = new THREE.Object3D();
  private currentCollection: Collection = 'Architecture';
  constructor(public scene: THREE.Scene, private exportMetadata = false) {}

  /** Semantic labels support export and selective authored replacements; batches remain global. */
  collection<T>(name: Collection, build: () => T): T {
    if (!this.exportMetadata) return build();
    const previous = this.currentCollection;
    const children = new Set(this.scene.children);
    this.currentCollection = name;
    try { return build(); }
    finally {
      for (const child of this.scene.children) {
        if (!children.has(child) && !child.userData.sourceCollection) child.userData.sourceCollection = name;
      }
      this.currentCollection = previous;
    }
  }

  add(geometry: THREE.BufferGeometry, material: THREE.Material, position: number[], scale: number[], rotation: number[] = [0, 0, 0], color?: THREE.ColorRepresentation) {
    const key = geometry.uuid + material.uuid;
    if (!this.batches.has(key)) this.batches.set(key, { geometry, material, matrices: [], colors: [], collections: [] });
    const batch = this.batches.get(key)!;
    this.dummy.position.set(position[0], position[1], position[2]);
    this.dummy.rotation.set(rotation[0], rotation[1], rotation[2]); this.dummy.scale.set(scale[0], scale[1], scale[2]); this.dummy.updateMatrix();
    batch.matrices.push(this.dummy.matrix.clone()); batch.colors.push(new THREE.Color(color ?? '#ffffff'));
    if (this.exportMetadata) batch.collections.push(this.currentCollection);
  }
  geometry(key: string, make: () => THREE.BufferGeometry) {
    if (!this.geometries.has(key)) this.geometries.set(key, make());
    return this.geometries.get(key)!;
  }
  box(m: THREE.Material, x: number, y: number, z: number, w: number, h: number, d: number, ry = 0, color?: THREE.ColorRepresentation) {
    this.add(this.geometry('box', () => new THREE.BoxGeometry()), m, [x, y, z], [w, h, d], [0, ry, 0], color);
  }
  cylinder(m: THREE.Material, x: number, y: number, z: number, r: number, h: number, rTop = r, segments = 12) {
    const ratio = rTop / r;
    this.add(this.geometry(`cylinder-${ratio}-${segments}`, () => new THREE.CylinderGeometry(ratio, 1, 1, segments)), m, [x, y, z], [r, h, r]);
  }
  sphere(m: THREE.Material, x: number, y: number, z: number, sx: number, sy = sx, sz = sx) {
    this.add(this.geometry('sphere', () => new THREE.SphereGeometry(1, 12, 8)), m, [x, y, z], [sx, sy, sz]);
  }
  rod(m: THREE.Material, a: number[], b: number[], radius: number, geometry?: THREE.BufferGeometry) {
    const start = new THREE.Vector3(...a as [number, number, number]), end = new THREE.Vector3(...b as [number, number, number]);
    const difference = end.clone().sub(start); const center = start.clone().add(end).multiplyScalar(.5);
    const quat = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), difference.clone().normalize());
    const euler = new THREE.Euler().setFromQuaternion(quat);
    this.add(geometry ?? this.geometry('rod', () => new THREE.CylinderGeometry(1, 1, 1, 8)), m, center.toArray(), [radius, difference.length(), radius], [euler.x, euler.y, euler.z]);
  }
  solid(x: number, y: number, z: number, w: number, h: number, d: number, label: string) { this.colliders.push(boxCollider(x, y, z, w, h, d, label)); }
  solidCylinder(x: number, y: number, z: number, radius: number, h: number, label: string) {
    this.colliders.push({ ...boxCollider(x, y, z, radius * 2, h, radius * 2, label), radius });
  }
  flush() {
    for (const { geometry, material, matrices, colors, collections } of this.batches.values()) {
      const mesh = new THREE.InstancedMesh(geometry, material, matrices.length);
      matrices.forEach((matrix, i) => { mesh.setMatrixAt(i, matrix); mesh.setColorAt(i, colors[i]); });
      mesh.castShadow = !material.transparent && !(material instanceof THREE.MeshBasicMaterial);
      mesh.receiveShadow = true; mesh.computeBoundingSphere(); mesh.matrixAutoUpdate = false;
      if (this.exportMetadata) mesh.userData.sourceCollections = collections;
      this.scene.add(mesh);
    }
    this.batches.clear();
  }
}
