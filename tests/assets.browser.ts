import { expect, test } from '@playwright/test';
import sharp from 'sharp';
// @ts-expect-error The ktx-parse writer bundled with Three ships without TypeScript definitions.
import { write, createDefaultContainer, KHR_DF_MODEL_UASTC } from 'three/addons/libs/ktx-parse.module.js';

// One triangle, no external buffers. Exercise GLTFLoader's binary path and PBR factors.
function triangle() {
  const bin = Buffer.from(new Float32Array([0, 0, 0, 1, 0, 0, 0, 1, 0]).buffer);
  const json = JSON.stringify({
    asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0 }],
    meshes: [{ primitives: [{ attributes: { POSITION: 0 }, material: 0 }] }],
    materials: [{ pbrMetallicRoughness: { metallicFactor: .6, roughnessFactor: .4 } }],
    buffers: [{ byteLength: bin.length }], bufferViews: [{ buffer: 0, byteLength: bin.length }],
    accessors: [{ bufferView: 0, componentType: 5126, type: 'VEC3', count: 3, min: [0, 0, 0], max: [1, 1, 0] }],
  });
  const padded = Buffer.from(json.padEnd(Math.ceil(json.length / 4) * 4));
  const header = Buffer.from(new Uint32Array([0x46546c67, 2, 28 + padded.length + bin.length, padded.length, 0x4e4f534a]).buffer);
  return Buffer.concat([header, padded, Buffer.from(new Uint32Array([bin.length, 0x004e4942]).buffer), bin]);
}

// One 4×4 UASTC solid-color block. Requires the actual Basis WASM worker.
function compressedTexture() {
  const data = createDefaultContainer();
  const levelData = new Uint8Array(16);
  levelData.set([0x17, 0x20, 0x60, 0x80, 0xff]);
  data.pixelWidth = data.pixelHeight = 4;
  data.levelCount = 1;
  data.levels = [{ levelData, uncompressedByteLength: 16 }];
  Object.assign(data.dataFormatDescriptor[0], {
    colorModel: KHR_DF_MODEL_UASTC, texelBlockDimension: [3, 3, 0, 0], bytesPlane: [16, 0, 0, 0, 0, 0, 0, 0],
    samples: [{ channelType: 0, bitOffset: 0, bitLength: 127, samplePosition: [0, 0, 0, 0], sampleLower: 0, sampleUpper: 0xffffffff }],
  });
  return Buffer.from(write(data));
}

test('lazy GLB, PBR maps, KTX2 transcoding, cache reuse and disposal leave colliders intact', async ({ page }) => {
  const requests: string[] = [];
  page.on('request', request => requests.push(request.url()));
  const image = await sharp({ create: { width: 1, height: 1, channels: 3, background: 'white' } }).png().toBuffer();
  await page.route('**/tile.png', route => route.fulfill({ contentType: 'image/png', body: image }));
  await page.route('**/tile.ktx2', route => route.fulfill({ contentType: 'image/ktx2', body: compressedTexture() }));
  await page.route('**/triangle.glb', route => route.fulfill({ contentType: 'model/gltf-binary', body: triangle() }));
  await page.goto('/?test=1');
  await page.evaluate(() => (window as any).__cafe.assetsReady());
  expect(requests.some(url => url.includes('basis_transcoder'))).toBeFalsy();
  const result = await page.evaluate(async () => {
    const { assets, colliders } = (window as any).__world;
    const initial = JSON.stringify(colliders);
    const [a, b] = await Promise.all([assets.loadModel('/triangle.glb'), assets.loadModel('/triangle.glb')]);
    a.position.x = 2;
    const [first, other] = [a.children[0], b.children[0]];
    const scale = { surfaceMetres: [2, 3], tileMetres: [1, .5] };
    const url = '/tile.png';
    const material = await assets.material({ maps: { map: url, normalMap: url, lightMap: url, roughnessMap: url }, scale });
    const color = await assets.texture(url, 'map', scale);
    const compressed = await assets.texture('/tile.ktx2', 'map');
    let disposals = 0;
    for (const obj of [first.geometry, first.material, color, material, compressed]) {
      obj.addEventListener('dispose', () => disposals++);
    }
    assets.release(a);
    const result = {
      independent: b.position.x === 0 && first.geometry === other.geometry && first.material === other.material,
      roughness: first.material.roughness, metalness: first.material.metalness, early: disposals,
      shared: color === material.map && material.roughnessMap === material.normalMap,
      spaces: [color.colorSpace, material.normalMap.colorSpace, material.lightMap.colorSpace],
      repeat: color.repeat.toArray(), baked: material.lightMap.repeat.toArray(), uv: material.lightMap.channel,
      transcode: [compressed.image.width, compressed.image.height, compressed.colorSpace],
    };
    assets.dispose();
    assets.dispose();
    const closed = await assets.loadModel('/triangle.glb').then(() => false, () => true);
    return { ...result, disposals, closed, intact: initial === JSON.stringify(colliders) };
  });
  expect(result).toEqual({
    independent: true, roughness: .4, metalness: .6, early: 0, shared: true, spaces: ['srgb', '', 'srgb-linear'],
    repeat: [2, 6], baked: [1, 1], uv: 1, transcode: [4, 4, 'srgb'], disposals: 5, closed: true, intact: true,
  });
  for (const filename of ['triangle.glb', 'tile.png', 'tile.ktx2']) {
    expect(requests.filter(url => url.endsWith(filename))).toHaveLength(1);
  }
  expect(requests.filter(url => url.includes('basis_transcoder'))).toHaveLength(2);
});
