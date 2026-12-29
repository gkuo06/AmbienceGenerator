import * as THREE from 'three';
import { Builder } from './builder';
import { Furniture } from './furniture';
import { ROOM } from './config';
import type { Materials } from './materials';

function archShape(cx: number, bottom: number, spring: number, radius: number) {
  const shape = new THREE.Shape();
  shape.moveTo(cx - radius, bottom); shape.lineTo(cx + radius, bottom); shape.lineTo(cx + radius, spring);
  shape.absarc(cx, spring, radius, 0, Math.PI, false); shape.lineTo(cx - radius, bottom);
  return shape;
}

export function architecture(b: Builder, m: Materials, f: Furniture) {
  b.box(m.floor, 0, -.12, 0, 14, .24, 12);
  b.box(m.plaster, 0, 7.12, 0, 14.5, .24, 12.5);
  for (const x of [-7.13, 7.13]) {
    b.box(m.plaster, x, 3.5, 0, .26, 7, 12.5); b.solid(x, 3.5, 0, .26, 7, 12.5, 'side wall');
    b.box(m.walnut, Math.sign(x) * 6.97, .65, 0, .09, 1.3, 12);
    for (const y of [.12, 1.28, 6.65, 6.83]) b.box(y > 6 ? m.stone : m.oak, Math.sign(x) * 6.91, y, 0, .15, .09, 12);
    for (let z = -5.8; z < 6; z += .78) {
      b.box(m.oak, Math.sign(x) * 6.9, .67, z, .05, 1.03, .035);
    }
  }
  b.box(m.plaster, 0, 3.5, -6.13, 14.5, 7, .26); b.solid(0, 3.5, -6.13, 14.5, 7, .26, 'north wall');
  b.solid(0, 3.5, 6.13, 14.5, 7, .26, 'front glazing');
  // Structural rear gallery: top surface is exactly Y=3.3, edge exactly Z=-2.
  b.box(m.floor, 0, 3.18, -4, 14, .24, 4);
  b.box(m.darkWood, 0, 3.09, -2.02, 14, .34, .14);
  b.box(m.oak, 0, 3.3, -1.99, 14, .065, .16);
  b.box(m.plaster, 0, 3.025, -4, 13.95, .04, 3.8);
  for (const x of [-3.65, 3.65]) {
    b.box(m.walnut, x, 1.49, -2.15, .19, 2.98, .19);
    b.box(m.oak, x, .16, -2.15, .28, .32, .28);
    b.box(m.oak, x, 2.9, -2.15, .31, .16, .31);
    b.solid(x, 1.5, -2.15, .23, 3, .23, 'gallery column');
    b.rod(m.walnut, [x, 2.4, -2.15], [x - .6, 3, -2.15], .055);
    b.rod(m.walnut, [x, 2.4, -2.15], [x + .6, 3, -2.15], .055);
  }
  // Full-width gallery rail stops at the east stair opening.
  const railEnd = 5.27;
  for (const y of [3.41, 4.3]) b.box(y > 4 ? m.walnut : m.brass, (-7 + railEnd) / 2, y, -1.96, 7 + railEnd, .065, .065);
  for (let x = -6.9; x < railEnd; x += .26) b.rod(m.brass, [x, 3.41, -1.96], [x, 4.29, -1.96], .014);
  for (let x = -6.9; x < railEnd; x += 1.3) { b.box(m.walnut, x, 3.83, -1.96, .065, 1.06, .065); b.sphere(m.brass, x, 4.37, -1.96, .046); }
  b.solid((-7 + railEnd) / 2, 3.85, -1.96, 7 + railEnd, 1.1, .12, 'gallery railing');

  const s = ROOM.stairs; const tread = (s.bottomZ - s.topZ) / s.count; const rise = s.rise / s.count;
  for (let i = 0; i < s.count; i++) {
    const h = (i + 1) * rise; const z = s.bottomZ - (i + .5) * tread;
    b.box(m.walnut, (s.minX + s.maxX) / 2, h / 2, z, s.maxX - s.minX, h, tread);
    b.box(m.oak, (s.minX + s.maxX) / 2, h - .018, z + .012, s.maxX - s.minX + .03, .036, tread + .025);
    if (i % 2 === 0) {
      b.rod(m.brass, [s.minX, h, z], [s.minX, h + 1, z], .019);
      b.solid(s.minX, h + .5, z, .08, 1, tread * 2, 'stair railing');
    }
  }
  for (const x of [s.minX, 6.92]) b.rod(m.walnut, [x, .96, s.bottomZ + .08], [x, 4.3, s.topZ - .08], .044);
  b.rod(m.brass, [s.minX, .17, s.bottomZ], [s.minX, 3.48, s.topZ], .022);
  b.box(m.walnut, s.minX, .52, s.bottomZ + .02, .09, 1.04, .09);
  b.sphere(m.brass, s.minX, 1.08, s.bottomZ + .02, .065);
  // Ceiling coffers and perimeter cornice remain above the open hall.
  for (const z of [-5.8, -2, 1.8, 5.8]) b.box(m.darkWood, 0, 6.91, z, 14, .18, .18);
  for (const x of [-6.8, -3.6, 0, 3.6, 6.8]) b.box(m.darkWood, x, 6.94, 0, .16, .12, 12);
  b.box(m.stone, 0, 6.75, -5.95, 14, .13, .12);
  southWindows(b, m);

  // Hearth sits on the north wall under the gallery, never mirrored.
  b.box(m.soot, 0, .86, -5.92, 2.25, 1.65, .08);
  b.box(m.stone, 0, .105, -5.49, 3.15, .21, .96);
  for (const x of [-1.18, 1.18]) {
    b.box(m.stone, x, .92, -5.62, .4, 1.64, .57);
    b.box(m.stone, x, .3, -5.61, .5, .23, .64);
    b.box(m.stone, x, 1.68, -5.61, .48, .18, .64);
  }
  b.box(m.stone, 0, 1.81, -5.62, 2.76, .28, .65);
  b.box(m.stone, 0, 1.99, -5.6, 2.99, .1, .79);
  b.box(m.stone, 0, 2.46, -5.81, 2.17, .83, .3);
  f.sign('L’HIVER', 'LIVRES · CAFÉ · TRANQUILLITÉ', 0, 2.48, -5.64, 1.55, .52);
  b.solid(0, 1.43, -5.58, 3.15, 2.86, 1.04, 'fireplace');
  b.rod(m.darkWood, [-.68, .29, -5.32], [.65, .3, -5.64], .085);
  b.rod(m.darkWood, [-.59, .37, -5.65], [.58, .39, -5.31], .08);
  b.rod(m.darkWood, [-.45, .48, -5.48], [.47, .46, -5.44], .07);
  for (let i = 0; i < 7; i++) b.sphere(m.ember, -.54 + i * .18, .255, -5.45 + Math.sin(i * 3) * .09, .035, .018, .028);
  for (const x of [-.82, .82]) { b.box(m.black, x, .24, -5.32, .06, .32, .42); b.sphere(m.brass, x, .43, -5.18, .04); }
  b.box(m.rug, 0, .014, -3.46, 4.93, .028, 2.04);
  f.armchair(-1.73, -3.45, -.53); f.armchair(1.73, -3.45, .53);
  b.cylinder(m.walnut, 0, .51, -3.51, .47, .09, .47, 28);
  b.cylinder(m.darkWood, 0, .25, -3.51, .06, .48);
  b.cylinder(m.darkWood, 0, .035, -3.51, .3, .06);
  b.solid(0, .28, -3.51, .94, .56, .94, 'hearth table');
  f.book(-.12, .56, -3.5); f.cup(.19, .56, -3.44);
  for (const x of [-5.4, -3.15, 3.15, 5.4]) f.bookshelf(x, 0, -5.72, 2.12, 2.88, 5);
  for (let x = -5.55; x <= 5.6; x += 2.22) f.bookshelf(x, 3.3, -5.72, 2.14, 3.1, 6);
  for (const x of [-4.89, -1.33, 2.22]) {
    f.table(x, -2.53, { floor: 3.3, width: 2.08, depth: .62, reading: true, chairs: false });
    f.chair(x, 3.3, -3.36, Math.PI);
  }
  f.bar();
  for (const x of [-2.155, 2.555]) for (const z of [-.133, 2.489]) f.table(x, z);
  f.table(-4.733, 4.844, { width: 1.4, depth: .78, reading: true });
  f.table(4.111, 4.8, { width: 1.3, depth: .78, reading: true });
  f.plant(-6.35, 0, 4.7, 1.1); f.plant(6.35, 3.3, -4.8, 1.2);
  // Side-wall prints, skirting and framed quiet details.
  for (const z of [-.3, 2.2]) {
    b.box(m.walnut, 6.95, 3.8, z, .1, 1.15, .82);
    f.sign('BOTANIQUE', 'ÉTUDES D’HIVER', 6.89, 3.8, z, .7, 1.02, -Math.PI / 2);
  }
  f.sign('LA GALERIE', 'PRENEZ VOTRE TEMPS', 6.88, 2.1, 4.25, .68, .36, -Math.PI / 2);
}

function southWindows(b: Builder, m: Materials) {
  const wall = new THREE.Shape(); wall.moveTo(-7, 0); wall.lineTo(7, 0); wall.lineTo(7, 7); wall.lineTo(-7, 7); wall.closePath();
  const windows = [-5.25, -2.63, 2.63, 5.25].map(x => ({ x, radius: 1.1, bottom: .45, spring: 4.65 }));
  windows.push({ x: 0, radius: .98, bottom: .03, spring: 3.25 });
  for (const w of windows) wall.holes.push(new THREE.Path(archShape(w.x, w.bottom, w.spring, w.radius).getPoints(32)));
  const mesh = new THREE.Mesh(new THREE.ExtrudeGeometry(wall, { depth: .26, bevelEnabled: false, curveSegments: 32 }), m.plaster);
  mesh.position.z = 6; mesh.receiveShadow = true; mesh.castShadow = true; b.scene.add(mesh);
  for (const w of windows) {
    const glass = new THREE.Mesh(new THREE.ShapeGeometry(archShape(w.x, w.bottom, w.spring, w.radius), 32), m.glass);
    glass.position.z = 6.07; b.scene.add(glass);
    const points: THREE.Vector3[] = [];
    points.push(new THREE.Vector3(w.x - w.radius, w.bottom, 5.96));
    points.push(new THREE.Vector3(w.x - w.radius, w.spring, 5.96));
    for (let i = 0; i <= 40; i++) { const a = Math.PI - i / 40 * Math.PI; points.push(new THREE.Vector3(w.x + Math.cos(a) * w.radius, w.spring + Math.sin(a) * w.radius, 5.96)); }
    points.push(new THREE.Vector3(w.x + w.radius, w.bottom, 5.96));
    for (let i = 1; i < points.length; i++) b.rod(m.darkWood, points[i - 1].toArray(), points[i].toArray(), .06);
    b.box(m.walnut, w.x, w.bottom, 5.96, w.radius * 2 + .18, .1, .22);
    b.box(m.darkWood, w.x, (w.bottom + w.spring) / 2, 5.96, .055, w.spring - w.bottom, .08);
    for (const y of w.x === 0 ? [2.6, w.spring] : [2.5, w.spring]) b.box(m.darkWood, w.x, y, 5.96, w.radius * 2, .055, .08);
    if (w.x !== 0) b.box(m.stone, w.x, .42, 5.83, w.radius * 2 + .2, .13, .4);
    else {
      for (const x of [-.11, .11]) b.rod(m.brass, [x, 1.02, 5.86], [x, 1.4, 5.86], .023);
      b.box(m.charcoal, 0, .4, 6, 1.9, .7, .08);
    }
    // Fine radial fanlight muntins.
    for (const a of [Math.PI / 4, Math.PI / 2, 3 * Math.PI / 4]) b.rod(m.darkWood, [w.x, w.spring, 5.96], [w.x + Math.cos(a) * w.radius, w.spring + Math.sin(a) * w.radius, 5.96], .018);
  }
}
