import * as THREE from 'three';
import { Builder } from './builder';
import { Furniture } from './furniture';
import { random, windowLight, type Materials } from './materials';

export function exterior(b: Builder, m: Materials, f: Furniture) {
  const rnd = random(200);
  // Both roads run under the four raised pavements. Curbs stop at the crossroads.
  b.box(m.road, 0, -.26, 0, 104, .2, 104);
  const drift = b.geometry('snowbank', () => new THREE.IcosahedronGeometry(1, 1));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const x = sx < 0 ? -16.3 : -9.6;
    const z = sz < 0 ? 9 : 16.6;
    b.box(m.snow, x + 20 * sx, -.16, z + 20 * sz, 40, .24, 40);
    b.box(m.facade, x + 20 * sx, -.105, z, 40, .16, .13);
    b.box(m.facade, x, -.105, z + 20 * sz, .13, .16, 40);
    for (let u = .36; u < 39; u += .77) {
      const h = .09 + rnd() * .17, w = .2 + rnd() * .18;
      b.add(drift, m.snow, [x + sx * u, -.04, z + .1 * sz], [.63, h, w]);
      b.add(drift, m.snow, [x + .1 * sx, -.04, z + sz * u], [w, h, .62]);
    }
  }
  const warm = windowLight(false), display = windowLight(true);
  const cool = new THREE.MeshStandardMaterial({ color: '#142e4e', roughness: .35 });
  const trim = new THREE.MeshStandardMaterial({ color: '#7892b1', roughness: .9 });
  const stucco = new THREE.MeshStandardMaterial({ roughness: 1 });
  // Local u follows the shopfront, d runs into the building, on either street.
  function facadeBoxes(x: number, z: number, west: boolean) {
    return (mat: THREE.Material, u: number, y: number, d: number, w: number, h: number, depth: number, tint?: string) =>
      b.box(mat, x + (west ? -d : u), y, z + (west ? u : d), w, h, depth, west ? -Math.PI / 2 : 0, tint);
  }
  function frontage(box: ReturnType<typeof facadeBoxes>, h: number, i: number) {
    for (const y of [3.08, 5.86, h - .08]) {
      box(trim, 0, y, -.07, 5.3, .13, .24);
      box(m.snow, 0, y + .1, -.1, 5.3, .07, .28);
    }
    for (const u of [-2.5, 2.5]) box(trim, u, h / 2, -.04, .16, h, .14);
    for (const y of [1.4, 4.43, 7.23]) for (const u of [-1.55, 0, 1.55]) {
      const shop = y < 2;
      const w = shop ? 1.38 : 1.04;
      const lit = rnd() < (shop ? .74 : .32);
      box(m.roof, u, y, -.06, w + .13, 2.04, .15);
      box(lit ? (shop ? display : warm) : cool, u, y, -.15, w, 1.88, .035);
      box(m.black, u, y, -.19, .046, 1.9, .035);
      for (const dy of [-.29, .39]) box(m.black, u, y + dy, -.19, w, .035, .035);
      box(trim, u, y - 1, -.18, w + .22, .11, .31);
      box(m.snow, u, y - .91, -.2, w + .24, .07, .34);
      if (!shop && i % 2 === 0) {
        box(m.black, u, y - .43, -.47, 1.33, .045, .045);
        for (let j = -3; j <= 3; j++) box(m.black, u + j * .21, y - .74, -.47, .018, .6, .02);
        box(trim, u, y - 1, -.26, 1.4, .1, .55);
      }
    }
    box(stucco, 0, 2.7, -.14, 4.87, .53, .34, ['#14352e', '#4c2626', '#20334d'][i % 3]);
    box(m.snow, 0, 2.97, -.17, 4.96, .07, .44);
  }
  function building(x: number, z: number, west: boolean, i: number, corner = false) {
    const box = facadeBoxes(x, z, west);
    const h = 8.8 + rnd() * 2.2;
    box(stucco, 0, h / 2, 2.65, 5.3, h, 5.3, ['#49678a', '#705f64', '#556988', '#415777'][i % 4]);
    frontage(box, h, i);
    // The far corner shop is visible from both sets of café windows.
    if (corner) frontage(facadeBoxes(x - 2.65, z - 2.65, !west), h, i);
    box(m.roof, 0, h + .65, 2.65, 5.3, 1.32, 5.55);
    box(m.snow, 0, h + 1.34, 2.65, 5.3, .12, 5.65);
    box(m.facade, 1, h + 1.9, 2, .63, 1.22, .6);
    box(m.snow, 1, h + 2.52, 2, .72, .1, .7);
  }
  for (let i = 0; i < 7; i++) {
    building(-6.4 + i * 5.3, 18.55, false, i);
    building(-18.45, 5.75 - i * 5.3, true, i);
  }
  for (let i = 0; i < 3; i++) {
    building(-18.45, 21.2 + i * 5.3, true, i + 1, i === 0);
    building(-26.4 - i * 5.3, 18.55, false, i);
  }
  for (let i = -1; i <= 1; i++) {
    building(-13 + 5.3 * i, 41, false, i + 1);
    building(-40, 12.8 + 5.3 * i, true, i + 1);
  }
  f.sign('BOULANGERIE', '', 4.2, 2.7, 18.225, 4.45, .45, Math.PI);
  f.sign('FLEURISTE', '', -6.4, 2.7, 18.225, 4.45, .45, Math.PI);
  f.sign('MAISON DU THÉ', '', -18.125, 2.7, 5.75, 4.45, .45, Math.PI / 2);
  f.sign('PÂTISSERIE', '', -18.125, 2.7, .45, 4.45, .45, Math.PI / 2);
  f.sign('CHOCOLATIER', '', -21.1, 2.7, 18.225, 4.45, .45, Math.PI);
  streetDetails(b, m, f);
}

function streetDetails(b: Builder, m: Materials, f: Furniture) {
  const rnd = random(413);
  const branch = b.geometry('winter-branch', () => new THREE.CylinderGeometry(.61, 1, 1, 6, 1, true));
  const snowcap = (p: number[], r: number) => [p[0], p[1] + r, p[2]];
  function limb(a: number[], angle: number, reach: number, rise: number, r: number, level: number) {
    const end = [a[0] + reach * Math.cos(angle), a[1] + rise, a[2] + reach * Math.sin(angle)];
    if (end[2] < 6.4 && end[0] > -7.4) return;
    b.rod(m.black, a, end, r, branch);
    if (level && reach > rise * .5) b.rod(m.snow, snowcap(a, r), snowcap(end, r * .6), r * .96, branch);
    if (!level) return;
    limb(end, angle + rnd() - .5, reach * .73, .3 + rise * .42, r * .64, level - 1);
    limb(end, angle + (rnd() > .5 ? 1 : -1) * (.6 + rnd()), reach * .57, rise * (.5 + rnd() * .48), r * .53, level - 1);
  }
  for (const [x, z] of [[-9, -9.4], [-9.1, -3.4], [-9.04, 3.5], [-16.9, -.6], [-17, 7.6], [-7.8, 17.3], [2.6, 17.2], [8.4, 8.4]]) {
    const scale = .87 + rnd() * .31;
    const h = 5.25 * scale;
    b.cylinder(m.black, x, h / 2 - .04, z, .145, h, .035);
    b.sphere(m.snow, x, -.025, z, .45, .14, .46);
    for (let i = 0; i < 10; i++) {
      const y = 1.85 + (h - 1.9) * i / 10;
      limb([x, y, z], i * 2.4 + rnd() * .55, (.68 + rnd() * .44) * (1 - i / 19), .55 + rnd() * .58, .069 - i * .003, 3);
    }
    limb([x, h - .2, z], 1.5, .27, .87, .039, 2);
  }

  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 64;
  const ctx = canvas.getContext('2d')!;
  const halo = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  halo.addColorStop(0, '#ffbd65'); halo.addColorStop(.28, '#ff97384d'); halo.addColorStop(1, '#ff832000');
  ctx.fillStyle = halo; ctx.fillRect(0, 0, 64, 64);
  const glow = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(canvas), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false });
  for (const [x, z] of [[-9, 8.35], [-9, -.7], [1.7, 8.42], [-9, -12], [-16.95, 4.8], [-16.95, -5.5], [10.5, 8.42], [-9, 17.25]]) {
    b.cylinder(m.black, x, .08, z, .22, .23);
    b.cylinder(m.black, x, .45, z, .135, .66, .083);
    b.cylinder(m.black, x, 1.97, z, .06, 2.86, .042);
    for (const y of [.8, 2.62, 3.19]) b.cylinder(m.black, x, y, z, .088, .08);
    b.cylinder(m.black, x, 3.4, z, .08, .17, .2);
    b.box(m.glow, x, 3.74, z, .28, .52, .28);
    for (const dx of [-1, 1]) for (const dz of [-1, 1]) {
      b.rod(m.black, [x + .14 * dx, 3.47, z + .14 * dz], [x + .175 * dx, 4, z + .175 * dz], .021);
    }
    b.box(m.black, x, 4.01, z, .43, .055, .43);
    b.cylinder(m.black, x, 4.13, z, .29, .21, .05, 8);
    b.cylinder(m.snow, x, 4.16, z, .28, .2, .05, 8);
    b.sphere(m.black, x, 4.28, z, .048, .082, .048);
    const aura = new THREE.Sprite(glow);
    aura.position.set(x, 3.75, z); aura.scale.setScalar(1.8); b.scene.add(aura);
    if (x === 1.7 || (x === -9 && z > -2)) {
      const light = new THREE.PointLight('#ffbf70', 18, 7, 2); light.position.set(x, 3.75, z); b.scene.add(light);
    }
  }
  b.box(m.roof, -8.4, 2.97, 8.35, 1.28, .28, .05);
  b.box(m.roof, -9, 2.65, 7.75, .05, .28, 1.28);
  f.sign('RUE DES LIVRES', '', -8.4, 2.97, 8.32, 1.26, .26, Math.PI);
  f.sign('RUE DU MARCHÉ', '', -8.97, 2.65, 7.75, 1.26, .26, Math.PI / 2);
  for (const [x, z] of [[-8.95, 6.2], [-7.1, 8.56], [-5.1, 8.56], [-16.7, 6], [-16.7, 8.25], [-16.7, 17.25], [-8.15, 17.25]]) {
    b.cylinder(m.black, x, .33, z, .075, .76, .058);
    b.cylinder(m.brass, x, .59, z, .067, .035);
    b.sphere(m.black, x, .71, z, .079);
    b.sphere(m.snow, x, .765, z, .083, .044, .083);
  }
}

export function createSnow(scene: THREE.Scene) {
  const count = 1800, rnd = random(809); const positions = new Float32Array(count * 3); const speeds = new Float32Array(count);
  // Interleave the two streets so Battery saver's shorter draw range covers both.
  for (let i = 0; i < count; i++) {
    const west = i % 3 === 0;
    positions[i * 3] = west ? -7.78 - rnd() * 13 : (rnd() - .5) * 42;
    positions[i * 3 + 1] = rnd() * 17;
    positions[i * 3 + 2] = west ? 6.55 - rnd() * 26 : 6.55 + rnd() * 17;
    speeds[i] = .3 + rnd() * .65;
  }
  const geometry = new THREE.BufferGeometry(); geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 32;
  const ctx = canvas.getContext('2d')!; const gradient = ctx.createRadialGradient(16, 16, 0, 16, 16, 16); gradient.addColorStop(0, '#ffffff'); gradient.addColorStop(.25, '#ffffff'); gradient.addColorStop(1, '#ffffff00'); ctx.fillStyle = gradient; ctx.fillRect(0, 0, 32, 32);
  const material = new THREE.PointsMaterial({ color: '#dbe9f5', size: .085, map: new THREE.CanvasTexture(canvas), transparent: true, opacity: .8, depthWrite: false, sizeAttenuation: true });
  const points = new THREE.Points(geometry, material); points.frustumCulled = false; scene.add(points);
  return { points, update(dt: number, time: number, reduced: boolean) {
    if (reduced) return;
    for (let i = 0; i < count; i++) { positions[i * 3] += Math.sin(time * .35 + i) * .06 * dt; positions[i * 3 + 1] -= speeds[i] * dt; if (positions[i * 3 + 1] < 0) positions[i * 3 + 1] = 17; }
    geometry.attributes.position.needsUpdate = true;
  } };
}
