import * as THREE from 'three';
import { Builder } from './builder';
import { Furniture } from './furniture';
import { random, type Materials } from './materials';

export function exterior(b: Builder, m: Materials, f: Furniture) {
  const rnd = random(200);
  b.box(m.snow, 0, -.22, 25, 70, .35, 42);
  b.box(m.road, 0, -.015, 12.8, 60, .03, 7.6);
  // Snowbanks, paving joints and a gently winding cleared street.
  for (const z of [8.83, 16.73]) {
    b.box(m.stone, 0, -.015, z, 60, .18, .2);
    for (let x = -25; x < 25; x += .7) b.sphere(m.snow, x, .055, z, .65, .15 + rnd() * .09, .36);
  }
  for (let x = -28; x < 28; x += 1.2) b.box(m.facade, x, -.035, 7.55, .014, .01, 2.1);
  const warmWindow = new THREE.MeshBasicMaterial({ color: '#bfa47b', toneMapped: true });
  const coolWindow = new THREE.MeshStandardMaterial({ color: '#182c40', roughness: .38 });
  for (let i = -3; i <= 3; i++) {
    const x = i * 5.3 + .7; const h = 8.4 + rnd() * 3;
    b.box(m.facade, x, h / 2, 21.2, 5.15, h, 5.5, 0, ['#bdad9b', '#d3bfa9', '#93a5ab', '#b7aa98'][Math.abs(i) % 4]);
    b.box(m.stone, x, .35, 18.39, 5.25, .7, .18);
    for (const y of [3, 5.8, h - .12]) {
      b.box(m.stone, x, y, 18.32, 5.32, .14, .28);
      b.box(m.snow, x, y + .08, 18.27, 5.34, .07, .31);
    }
    for (const xx of [x - 2.45, x + 2.45]) b.box(m.stone, xx, h / 2, 18.38, .19, h, .2);
    for (const yy of [1.5, 4.3, 7.2]) for (const xx of [x - 1.5, x, x + 1.5]) {
      b.box(m.darkWood, xx, yy, 18.39, 1.03, 1.85, .13);
      b.box(rnd() > .55 ? warmWindow : coolWindow, xx, yy, 18.3, .89, 1.69, .035);
      b.box(m.stone, xx, yy - .91, 18.21, 1.2, .09, .3);
      b.box(m.snow, xx, yy - .85, 18.2, 1.22, .07, .31);
      b.box(m.darkWood, xx, yy, 18.27, .055, 1.75, .04); b.box(m.darkWood, xx, yy + .15, 18.26, .94, .045, .05);
      if (yy > 3 && i % 2 === 0) {
        b.box(m.black, xx, yy - .5, 17.94, 1.2, .045, .05);
        for (let j = -2; j <= 2; j++) b.box(m.black, xx + j * .23, yy - .7, 17.94, .016, .4, .02);
      }
    }
    b.box(m.roof, x, h + .7, 21.2, 5.5, 1.5, 5.8);
    b.box(m.snow, x, h + 1.47, 21.2, 5.6, .14, 5.9);
    b.box(m.facade, x + 1, h + 2, 21.4, .55, 1.2, .65);
    b.box(m.snow, x + 1, h + 2.63, 21.4, .66, .09, .76);
  }
  f.sign('BOULANGERIE', 'PAIN AU LEVAIN', .7, 2.8, 18.2, 3.9, .45, Math.PI);
  f.sign('FLEURISTE', 'FLEURS DE SAISON', -9.9, 2.7, 18.2, 3.8, .42, Math.PI);
  for (const x of [-8, 1.7, 10.5]) {
    b.cylinder(m.black, x, .09, 8.42, .21, .18);
    b.cylinder(m.black, x, 1.8, 8.42, .045, 3.6);
    b.cylinder(m.black, x, 3.45, 8.42, .17, .15, .1);
    b.box(m.glow, x, 3.77, 8.42, .25, .48, .25);
    for (const dx of [-.15, .15]) for (const dz of [-.15, .15]) b.box(m.black, x + dx, 3.77, 8.42 + dz, .025, .5, .025);
    b.cylinder(m.black, x, 4.08, 8.42, .27, .19, 0, 4);
    b.sphere(m.snow, x, 4.17, 8.42, .22, .045, .22);
    const light = new THREE.PointLight('#ffcf8d', 16, 7, 2); light.position.set(x, 3.75, 8.42); b.scene.add(light);
  }
  for (const x of [-9.5, 8.4]) {
    b.rod(m.darkWood, [x, 0, 17.2], [x + .2, 5.4, 17.2], .12);
    for (let j = 0; j < 12; j++) {
      const a = j * 2.4, y = 2.3 + j * .24;
      const end = [x + Math.cos(a) * (1.3 + rnd()), y + .9, 17.2 + Math.sin(a) * 1.5];
      b.rod(m.darkWood, [x + .1, y - .5, 17.2], end, .028);
      b.rod(m.snow, [x + .1, y - .46, 17.2], [end[0], end[1] + .03, end[2]], .013);
    }
  }
}

export function createSnow(scene: THREE.Scene) {
  const count = 1800, rnd = random(809); const positions = new Float32Array(count * 3); const speeds = new Float32Array(count);
  for (let i = 0; i < count; i++) { positions[i * 3] = (rnd() - .5) * 48; positions[i * 3 + 1] = rnd() * 17; positions[i * 3 + 2] = 6.55 + rnd() * 27; speeds[i] = .3 + rnd() * .65; }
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
