import { test } from 'node:test';
import assert from 'node:assert/strict';
import { BoxGeometry, Group, InstancedMesh, Mesh, MeshStandardMaterial, Scene } from 'three';
import { Builder } from '../src/world/builder';
import { authoredFireplace, fireplaceVisibility } from '../src/world/fireplaceAsset';

function world() {
  const scene = new Scene(), material = new MeshStandardMaterial(), builder = new Builder(scene, true);
  builder.collection('Furniture', () => builder.box(material, 4, 1, -5, .4, .2, .3, .1, '#cc9988'));
  builder.collection('Fireplace', () => {
    builder.box(material, 0, 1, -5.6, .5, 1, .4, 0, '#ffffff');
    builder.solid(0, 1, -5.6, 3, 2, 1, 'fireplace');
    const sign = new Mesh(new BoxGeometry(.2, .1, .01), material);
    sign.userData.keepWithFireplace = true; scene.add(sign);
  });
  builder.collection('Furniture', () => builder.box(material, -4, 1, -5, .5, .2, .3, -.1, '#668822'));
  builder.flush();
  return { scene, builder, mesh: scene.children.find(o => o instanceof InstancedMesh) as InstancedMesh };
}

test('fireplace replacement compacts a shared batch and restores matrices, colors and colliders exactly', () => {
  const { scene, builder, mesh } = world();
  const matrices = mesh.instanceMatrix.array.slice(), colors = mesh.instanceColor!.array.slice();
  const colliders = JSON.stringify(builder.colliders);
  const visibility = fireplaceVisibility(scene);
  assert.equal(visibility.removed, 1);
  visibility.set(false);
  assert.equal(mesh.count, 2);
  assert.deepEqual(mesh.instanceMatrix.array.slice(0, 16), matrices.slice(0, 16));
  assert.deepEqual(mesh.instanceMatrix.array.slice(16, 32), matrices.slice(32, 48));
  assert.deepEqual(mesh.instanceColor!.array.slice(3, 6), colors.slice(6, 9));
  assert.equal(scene.children[0].visible, true, 'retained sign stays visible');
  visibility.set(true);
  assert.equal(mesh.count, 3);
  assert.deepEqual(mesh.instanceMatrix.array, matrices);
  assert.deepEqual(mesh.instanceColor!.array, colors);
  assert.equal(JSON.stringify(builder.colliders), colliders);
});

test('failed or out-of-bounds authored assets keep the original fireplace visible', async () => {
  const { scene, mesh } = world();
  const model = new Group(); model.add(new Mesh(new BoxGeometry(30, 20, 30), new MeshStandardMaterial()));
  let released = 0;
  const asset = authoredFireplace(scene, { loadModel: async () => model, release: () => { released++; } }, true, () => {});
  await asset.ready;
  assert.equal(asset.snapshot().state, 'fallback');
  assert.equal(mesh.count, 3);
  assert.equal(released, 1);
  assert.equal(model.parent, null);
  asset.dispose();
});

test('disposal during a pending asset load releases it without hiding the fallback', async () => {
  const { scene, mesh } = world();
  let finish!: (model: Group) => void, released = 0, changed = 0;
  const pending = new Promise<Group>(resolve => { finish = resolve; });
  const asset = authoredFireplace(scene, { loadModel: () => pending, release: () => { released++; } }, true, () => { changed++; });
  asset.dispose(); finish(new Group()); await asset.ready;
  assert.equal(mesh.count, 3); assert.equal(released, 1); assert.equal(changed, 0);
});
