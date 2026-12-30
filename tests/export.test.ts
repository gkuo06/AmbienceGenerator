import { test } from 'node:test';
import assert from 'node:assert/strict';
import { BoxGeometry, Mesh, MeshStandardMaterial, Scene, type InstancedMesh } from 'three';
import { Builder } from '../src/world/builder';

test('export collections preserve global batches, placement, colors and colliders', () => {
  const material = new MeshStandardMaterial();
  function make(metadata: boolean) {
    const scene = new Scene();
    const builder = new Builder(scene, metadata);
    builder.collection('Fireplace', () => {
      builder.box(material, 1, 2, 3, .5, .8, .7, .2, '#ffcc80');
      builder.solid(1, 2, 3, .5, .8, .7, 'visible component collider');
    });
    builder.collection('Furniture', () => builder.box(material, -1, 0, 4, 1, 2, 3));
    builder.flush();
    return { scene, builder, mesh: scene.children[0] as InstancedMesh };
  }
  const runtime = make(false), exported = make(true);
  assert.equal(runtime.scene.children.length, 1);
  assert.equal(exported.scene.children.length, 1);
  assert.equal(exported.mesh.count, 2);
  assert.deepEqual(exported.mesh.instanceMatrix.array, runtime.mesh.instanceMatrix.array);
  assert.deepEqual(exported.mesh.instanceColor!.array, runtime.mesh.instanceColor!.array);
  assert.deepEqual(exported.builder.colliders, runtime.builder.colliders);
  assert.deepEqual(runtime.mesh.userData, {});
  assert.deepEqual(exported.mesh.userData.sourceCollections, ['Fireplace', 'Furniture']);
});

test('nested collection scopes label standalone geometry and restore after failures', () => {
  const scene = new Scene(); const builder = new Builder(scene, true);
  const material = new MeshStandardMaterial();
  const sign = new Mesh(new BoxGeometry(), material);
  builder.collection('Architecture', () => {
    builder.collection('Decorations', () => scene.add(sign));
    assert.throws(() => builder.collection('Fireplace', () => { throw new Error('interrupted build'); }));
    builder.box(material, 0, 0, 0, 1, 1, 1);
  });
  builder.flush();
  assert.equal(sign.userData.sourceCollection, 'Decorations');
  assert.deepEqual(scene.children[1].userData.sourceCollections, ['Architecture']);
});
