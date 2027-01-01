import * as THREE from 'three';
import { Builder } from './builder';
import { Furniture } from './furniture';
import { GALLERY_TABLES, HALL_TABLES, HEARTH_CHAIR, ROOM, WINDOW_TABLE } from './config';
import type { Materials } from './materials';

function archShape(cx: number, bottom: number, spring: number, radius: number) {
  const shape = new THREE.Shape();
  shape.moveTo(cx - radius, bottom); shape.lineTo(cx + radius, bottom); shape.lineTo(cx + radius, spring);
  shape.absarc(cx, spring, radius, 0, Math.PI, false); shape.lineTo(cx - radius, bottom);
  return shape;
}

export function architecture(b: Builder, m: Materials, f: Furniture, study = false, fen = false, east = false, fireside = false) {
  const { galleryEdgeZ: edge, galleryBackZ: back, galleryY } = ROOM;
  const depth = 6 - back;
  const middle = (6 + back) / 2;
  b.box(m.floor, 0, -.12, 0, 14, .24, 12);
  b.box(m.plaster, 0, 7.12, middle, 14.5, .24, depth + .5);
  b.box(m.plaster, 7.13, 3.5, middle, .26, 7, depth + .5);
  westWindows(b, m);
  for (const x of [-7.13, 7.13]) {
    b.solid(x, 3.5, middle, .26, 7, depth + .5, x < 0 ? 'west glazing' : 'side wall');
    for (const y of [6.65, 6.83]) b.box(m.stone, Math.sign(x) * 6.91, y, middle, .15, .09, depth);
    b.box(m.walnut, Math.sign(x) * 6.97, galleryY + .46, (edge + back) / 2, .09, .92, edge - back);
  }
  b.box(m.walnut, 6.97, .65, 0, .09, 1.3, 12);
  for (const y of [.12, 1.28]) b.box(m.oak, 6.91, y, 0, .15, .09, 12);
  for (let z = -5.8; z < 6; z += .78) b.box(m.oak, 6.9, .67, z, .05, 1.03, .035);
  // Two separate north walls let the gallery continue behind the fireplace.
  b.box(m.plaster, 0, 1.55, -6.13, 14.5, 3.1, .26);
  b.solid(0, 1.55, -6.13, 14.5, 3.1, .26, 'north wall');
  b.box(m.plaster, 0, 5, back - .13, 14.5, 4, .26);
  b.solid(0, 5, back - .13, 14.5, 4, .26, 'gallery wall');
  b.solid(0, 3.5, 6.13, 14.5, 7, .26, 'front glazing');
  b.collection('Mezzanine', () => {
  b.box(m.floor, 0, galleryY - .12, (edge + back) / 2, 14, .24, edge - back);
  const railEnd = ROOM.stairs.minX;
  const railMid = (railEnd - 7) / 2;
  b.box(m.darkWood, railMid, 3.13, edge, railEnd + 7, .34, .16);
  b.box(m.walnut, railMid, 3.27, edge + .03, railEnd + 7, .07, .19);
  b.box(m.brass, railMid, 3.02, edge + .09, railEnd + 7, .018, .035);
  b.box(m.walnut, 0, 3.04, (edge + back) / 2, 14, .04, edge - back);
  for (const x of [-6.65, -1.65, 1.65, 5.12]) {
    b.box(m.walnut, x, 1.5, -5.59, .17, 3, .65);
    b.box(m.oak, x, 2.88, -5.55, .28, .16, .78);
    b.solid(x, 1.5, -5.59, .17, 3, .65, 'shelf pilaster');
  }
  // Full-width gallery rail stops at the east stair opening.
  const railZ = edge + .025;
  for (const y of [3.41, 4.3]) b.box(y > 4 ? m.walnut : m.brass, railMid, y, railZ, 7 + railEnd, .065, .065);
  for (let x = -6.9; x < railEnd; x += .26) b.rod(m.brass, [x, 3.41, railZ], [x, 4.29, railZ], .014);
  for (let x = -6.9; x < railEnd; x += 1.3) { b.box(m.walnut, x, 3.83, railZ, .065, 1.06, .065); b.sphere(m.brass, x, 4.37, railZ, .046); }
  b.box(m.walnut, railEnd, 3.83, railZ, .09, 1.06, .09);
  b.sphere(m.brass, railEnd, 4.39, railZ, .06);
  b.solid(railMid, 3.85, railZ, 7 + railEnd, 1.1, .12, 'gallery railing');

  const s = ROOM.stairs; const tread = (s.bottomZ - s.topZ) / s.count; const rise = s.rise / s.count;
  const railBottom = { z: s.bottomZ + .02, y: 1 };
  const railTop = { z: railZ, y: galleryY + 1 };
  for (let i = 0; i < s.count; i++) {
    const h = (i + 1) * rise; const z = s.bottomZ - (i + .5) * tread;
    b.box(m.walnut, (s.minX + s.maxX) / 2, h / 2, z, s.maxX - s.minX, h, tread);
    b.box(m.oak, (s.minX + s.maxX) / 2, h - .018, z + .012, s.maxX - s.minX + .03, .036, tread + .025);
    if (i % 2 === 0) {
      // End each baluster inside the sloping handrail at its exact tread position.
      const railY = THREE.MathUtils.mapLinear(z, railBottom.z, railTop.z, railBottom.y, railTop.y);
      b.rod(m.brass, [s.minX, h, z], [s.minX, railY, z], .019);
      b.solid(s.minX, (h + 1) / 2, z, .08, h + 1, tread * 2, 'stair railing');
    }
  }
  for (const x of [s.minX, 6.92]) b.rod(m.walnut, [x, railBottom.y, railBottom.z], [x, railTop.y, railTop.z], .044);
  b.rod(m.brass, [s.minX, .17, s.bottomZ], [s.minX, 3.48, s.topZ], .022);
  b.box(m.walnut, s.minX, .52, railBottom.z, .09, 1.04, .09);
  b.sphere(m.brass, s.minX, 1.08, railBottom.z, .065);
  });
  // Ceiling coffers and perimeter cornice remain above the open hall.
  for (const z of [back + .2, edge, -1.55, 2.12, 5.8]) b.box(m.darkWood, 0, 6.91, z, 14, .18, .18);
  for (const x of [-6.8, -3.6, 0, 3.6, 6.8]) b.box(m.darkWood, x, 6.94, middle, .16, .12, depth);
  b.box(m.stone, 0, 6.75, back + .05, 14, .13, .12);
  southWindows(b, m);

  // Hearth sits on the north wall under the gallery, never mirrored.
  b.collection('Fireplace', () => {
  b.box(m.soot, 0, .86, -5.92, 2.25, 1.65, .08);
  b.box(m.stone, 0, .105, -5.49, 3.15, .21, .96);
  for (const x of [-1.18, 1.18]) {
    b.box(m.stone, x, .92, -5.62, .4, 1.64, .57);
    b.box(m.stone, x, .3, -5.61, .5, .23, .64);
    b.box(m.stone, x, 1.68, -5.61, .48, .18, .64);
  }
  b.box(m.stone, 0, 1.81, -5.62, 2.76, .28, .65);
  b.box(m.stone, 0, 1.99, -5.6, 2.99, .1, .79);
  b.box(m.stone, 0, 2.5, -5.81, 2.17, 1, .3);
  b.box(m.stone, 0, 2.94, -5.61, 2.53, .14, .82);
  f.sign('L’HIVER', 'LIVRES · CAFÉ · TRANQUILLITÉ', 0, 2.48, -5.64, 1.55, .52).userData.keepWithFireplace = true;
  b.solid(0, 1.43, -5.58, 3.15, 2.86, 1.04, 'fireplace');
  b.rod(m.darkWood, [-.68, .29, -5.32], [.65, .3, -5.64], .085);
  b.rod(m.darkWood, [-.59, .37, -5.65], [.58, .39, -5.31], .08);
  b.rod(m.darkWood, [-.45, .48, -5.48], [.47, .46, -5.44], .07);
  for (let i = 0; i < 7; i++) b.sphere(m.ember, -.54 + i * .18, .255, -5.45 + Math.sin(i * 3) * .09, .035, .018, .028);
  for (const x of [-.82, .82]) { b.box(m.black, x, .24, -5.32, .06, .32, .42); b.sphere(m.brass, x, .43, -5.18, .04); }
  });
  b.collection('Furniture', () => {
  const setting = (make: () => void) => fireside ? b.collection('FiresideProps', make) : make();
  setting(() => b.box(m.rug, 0, .014, -3.46, 4.93, .028, 2.04));
  const seated = () => f.armchair(HEARTH_CHAIR.x, HEARTH_CHAIR.z, -.53);
  if (fen) b.collection('HearthStudy', seated);
  else seated();
  const opposite = () => f.armchair(-HEARTH_CHAIR.x, HEARTH_CHAIR.z, .53);
  if (study) b.collection('HearthStudy', opposite);
  else opposite();
  setting(() => {
    const coffeeZ = -4.12;
    b.cylinder(m.walnut, 0, .51, coffeeZ, .47, .09, .47, 28);
    b.cylinder(m.darkWood, 0, .25, coffeeZ, .06, .48);
    b.cylinder(m.darkWood, 0, .035, coffeeZ, .3, .06);
    b.solid(0, .28, coffeeZ, .94, .56, .94, 'hearth table');
    f.book(.19, .555, coffeeZ + .08); f.cup(-.23, .555, coffeeZ - .03, -1.3);
  });
  });
  b.collection('Bookshelves', () => {
  for (const x of [-5.35, -2.95]) f.bookshelf(x, 0, -5.72, 2.33, 2.88, 5);
  const adjacent = () => f.bookshelf(2.57, 0, -5.72, 1.59, 2.88, 5);
  if (study) b.collection('HearthStudy', adjacent);
  else adjacent();
  const end = () => f.bookshelf(4.22, 0, -5.72, 1.59, 2.88, 5);
  if (east) b.collection('HearthStudy', end);
  else end();
  b.box(m.walnut, 5.23, 1.51, -5.55, .13, 3.02, .84);
  for (let x = -5.55; x <= 5.6; x += 2.22) f.bookshelf(x, galleryY, back + .28, 2.14, 3.1, 6);
  });
  b.collection('Furniture', () => {
  for (const table of GALLERY_TABLES) f.galleryTable(table);
  f.bar();
  for (const table of [...HALL_TABLES, WINDOW_TABLE]) f.table(table.x, table.z, table);
  });
  b.collection('Decorations', () => {
  f.plant(-6.35, 0, 4.7, 1.1); f.plant(6.35, galleryY, back + 1.1, 1.2);
  // Side-wall prints, skirting and framed quiet details.
  for (const z of [-.3, 2.2]) {
    b.box(m.walnut, 6.95, 3.8, z, .1, 1.15, .82);
    f.sign('BOTANIQUE', 'ÉTUDES D’HIVER', 6.89, 3.8, z, .7, 1.02, -Math.PI / 2);
  }
  f.sign('LA GALERIE', 'PRENEZ VOTRE TEMPS', 6.88, 2.1, ROOM.stairs.bottomZ + .65, .68, .36, -Math.PI / 2);
  });
}

function westWindows(b: Builder, m: Materials) {
  // In this wall's local space, horizontal distance runs south along the street.
  const wall = new THREE.Shape();
  const start = ROOM.galleryBackZ - .25;
  wall.moveTo(start, 0); wall.lineTo(6.25, 0); wall.lineTo(6.25, 7); wall.lineTo(start, 7); wall.closePath();
  const radius = 1.15, spring = 5.1;
  const point = (z: number, y: number, x = -6.955) => [x, y, z];
  for (const z of [-3.66, -.99, 1.68, 4.35]) {
    // The two middle openings start above the continuous, opaque back bar.
    const aboveBar = z > -2 && z < 2.7;
    const bottom = aboveBar ? 2.97 : .48;
    const opening = archShape(z, bottom, spring, radius);
    wall.holes.push(new THREE.Path(opening.getPoints(32)));
    const glass = new THREE.Mesh(new THREE.ShapeGeometry(opening, 32), m.glass);
    glass.rotation.y = -Math.PI / 2; glass.position.x = -7.07; b.scene.add(glass);
    const height = spring - bottom;
    for (const side of [-1, 1]) {
      b.box(m.darkWood, -6.97, bottom + height / 2, z + side * radius, .16, height, .105);
      b.box(m.black, -6.958, bottom + height / 2, z + side * radius / 3, .07, height, .043);
    }
    for (const y of aboveBar ? [bottom, 4.04, spring] : [bottom, 1.67, 2.97, 4.04, spring]) {
      b.box(m.black, -6.955, y, z, .095, y === spring || y === bottom ? .085 : .041, radius * 2);
    }
    // Rounded outer frame, inner fan and radial glazing bars.
    for (const r of [radius, .46]) {
      let previous = point(z + r, spring);
      for (let i = 1; i <= 32; i++) {
        const a = Math.PI * i / 32;
        const next = point(z + r * Math.cos(a), spring + r * Math.sin(a));
        b.rod(r === radius ? m.darkWood : m.black, previous, next, r === radius ? .057 : .022);
        previous = next;
      }
    }
    for (let i = 1; i < 6; i++) {
      const a = Math.PI * i / 6;
      const at = (r: number) => point(z + r * Math.cos(a), spring + r * Math.sin(a));
      b.rod(m.black, at(.46), at(radius), .018);
    }
    if (!aboveBar) {
      b.box(m.stone, -6.92, .435, z, .32, .115, 2.5);
      b.solid(-6.92, .435, z, .32, .115, 2.5, 'west sill');
      b.box(m.walnut, -6.96, .19, z, .1, .38, 2.46);
    }
  }
  const mesh = new THREE.Mesh(new THREE.ExtrudeGeometry(wall, { depth: .26, bevelEnabled: false, curveSegments: 32 }), m.plaster);
  mesh.rotation.y = -Math.PI / 2; mesh.position.x = -7;
  mesh.receiveShadow = mesh.castShadow = true;
  b.scene.add(mesh);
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
    if (w.x !== 0) {
      b.box(m.stone, w.x, .42, 5.83, w.radius * 2 + .2, .13, .4);
      b.solid(w.x, .42, 5.83, w.radius * 2 + .2, .13, .4, 'window sill');
    } else {
      for (const x of [-.11, .11]) b.rod(m.brass, [x, 1.02, 5.86], [x, 1.4, 5.86], .023);
      b.box(m.charcoal, 0, .4, 6, 1.9, .7, .08);
    }
    // Fine radial fanlight muntins.
    for (const a of [Math.PI / 4, Math.PI / 2, 3 * Math.PI / 4]) b.rod(m.darkWood, [w.x, w.spring, 5.96], [w.x + Math.cos(a) * w.radius, w.spring + Math.sin(a) * w.radius, 5.96], .018);
  }
}
