import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Group, InstancedMesh, Mesh, MeshStandardMaterial, Scene, SphereGeometry, Texture } from 'three';
import { Builder } from '../src/world/builder';
import { collectionVisibility, fireplaceVisibility } from '../src/world/fireplaceAsset';
import { hearthStudy, hearthMode } from '../src/world/hearthStudy';

function fixture() {
  const scene = new Scene(), builder = new Builder(scene, true), m = new MeshStandardMaterial();
  for (const [i, k] of (['HearthStudy', 'Furniture', 'Fireplace'] as const).entries()) {
    builder.collection(k, () => builder.box(m, i, 1, -5, 1, 1, 1, 0, '#874500'));
  }
  builder.flush();
  const batch = scene.children[0] as InstancedMesh;
  const fire = fireplaceVisibility(scene);
  const shadow = new Mesh();
  const root = new Group();
  const surface = new MeshStandardMaterial({ map: new Texture(), emissiveMap: new Texture(), normalMap: new Texture(), roughnessMap: new Texture(), metalnessMap: new Texture() });
  for (const [i, name] of ['Fauteuil', 'Rayon'].entries()) {
    const geometry = new SphereGeometry(.50, 48, 32);
    geometry.setAttribute('uv1', geometry.attributes.uv);
    geometry.scale(1, 1, .41);
    const mesh = new Mesh(geometry, surface);
    mesh.name = name;
    mesh.position.set(i ? 2.57 : 1.73, .57, i ? -5.72 : -3.45);
    root.add(mesh);
  }
  let releases = 0;
  const library = {
    loadModel: async () => root, texture: async () => new Texture(),
    release: (g: Group) => { releases++; g.removeFromParent(); },
  };
  return { library, scene, root, batch, fire, shadow, count: () => releases };
}

test('hearth swap restores shared batches in reverse order and disposes owned materials once', async () => {
  for (let i = 0; i < 3; i++) {
    const { scene, root, batch, fire, shadow, library, count } = fixture();
    const old = shadow.material, matrices = batch.instanceMatrix.array.slice();
    const study = hearthStudy(scene, library, 'baked', Promise.resolve().then(() => fire.set(false)), shadow, () => {});
    await study.ready;
    assert.equal(study.snapshot().state, 'baked');
    assert.deepEqual(batch.userData.sourceCollections, ['Furniture']);
    let disposed = 0;
    for (const m of [shadow.material, (root.children[0] as Mesh).material].flat()) m.addEventListener('dispose', () => disposed++);
    study.dispose(); study.dispose();
    assert.equal(count(), 1);
    assert.equal(disposed, 2);
    assert.equal(shadow.material, old);
    assert.equal(root.parent, null);
    assert.deepEqual(batch.userData.sourceCollections, ['HearthStudy', 'Furniture']);
    fire.set(true);
    assert.deepEqual(batch.instanceMatrix.array, matrices);
  }
});

test('teardown during asynchronous loading releases late clones without touching the originals', async () => {
  const { scene, shadow, library, count, batch } = fixture();
  const study = hearthStudy(scene, library, 'geometry', Promise.resolve(), shadow, () => {});
  study.dispose();
  await study.ready;
  assert.equal(batch.count, 3);
  assert.equal(count(), 1);
});

test('only the public experimental choices opt in, including no implicit chair probe', () => {
  for (const code of ['optimized', 'expanded', 'baked', 'geometry', 'fireside', 'still']) assert.equal(hearthMode(code), code);
  for (const code of ['', 'chair', 'next', 'D', null]) assert.equal(hearthMode(code), 'original');
});

test('expanded instances share geometry and surfaces but release placement materials and receivers exactly once', async () => {
  for (let cycle = 0; cycle < 3; cycle++) {
    const { scene, root, batch, shadow, library, count } = fixture();
    const west = new Mesh();
    west.name = 'FenContact';
    scene.add(west);
    const original = [shadow.material, west.material];
    const requests: string[] = [];
    const study = hearthStudy(scene, { ...library, supportsBlocks: () => false, texture: async (url: string) => {
      requests.push(url); return new Texture();
    } }, 'chair', Promise.resolve(), shadow, () => {});
    await study.ready;
    assert.equal(study.snapshot().state, 'chair');
    assert(!requests.some(p => p.endsWith('.ktx2') || p.includes('east')));
    const [oat, shelf, fen] = root.children as Mesh<any, MeshStandardMaterial>[];
    assert.equal(oat.geometry, fen.geometry);
    assert.equal(shelf.material, oat.material);
    assert.equal(fen.material.normalMap, oat.material.normalMap);
    assert.equal(fen.material.roughnessMap, oat.material.metalnessMap);
    assert.notEqual(fen.material.lightMap, oat.material.lightMap);
    let owned = 0, shared = 0;
    for (const m of [shadow.material, west.material, oat.material, fen.material].flat())
      m.addEventListener('dispose', () => owned++);
    fen.material.map!.addEventListener('dispose', () => shared++);
    oat.geometry.addEventListener('dispose', () => shared++);
    study.dispose(); study.dispose();
    assert.equal(count(), 1);
    assert.equal(owned, 4);
    assert.equal(shared, 0);
    assert.equal(batch.count, 3);
    assert.deepEqual(original, [shadow.material, west.material]);
  }
});

test('late secondary GLB is released even if the primary model failed or disposal won the race', async () => {
  for (const cancel of [false,true]) {
    const { scene, batch, library, shadow, root, count } = fixture();
    const study = hearthStudy(scene, { ...library, loadModel: async (url: string) => {
      if (url.endsWith('pair.glb')) throw new Error('Missing main GLB');
      await Promise.resolve(); return root;
    } }, 'expanded', Promise.resolve(), shadow, () => {});
    if (cancel) study.dispose();
    await study.ready;
    if (!cancel) assert.equal(study.snapshot().state, 'fallback');
    study.dispose();
    assert.equal(count(), 1);
    assert.equal(batch.count, 3);
  }
});

test('the foreground restores the surviving batch before prior authored swaps unwind', () => {
  const scene=new Scene(), builder=new Builder(scene,true), material=new MeshStandardMaterial();
  for(const [i,label] of (['Fireplace','Furniture','HearthStudy','FiresideProps','Architecture'] as const).entries()){
    builder.collection(label,()=>builder.box(material,i,0,-4,1,1,1,0,'#abeecc'));
  }
  builder.flush();
  const mesh=scene.children[0] as InstancedMesh;
  const original=Array.from(mesh.instanceMatrix.array);
  const history=(['Fireplace','HearthStudy','FiresideProps'] as const).map(label=>{
    const swap=collectionVisibility(scene,label);
    assert.equal(swap.removed,1);
    swap.set(false);return swap;
  });
  assert.equal(mesh.count,2);
  assert.deepEqual(mesh.userData.sourceCollections,['Furniture','Architecture']);
  history.reverse().forEach(s=>s.set(true));
  assert.deepEqual(Array.from(mesh.instanceMatrix.array),original);
  assert.equal(mesh.count,5);
});
