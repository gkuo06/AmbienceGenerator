import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Builder } from './builder';
import { chairFootprint, chairOffset, HEARTH_CHAIR } from './config';
import { labelTexture, random, type Materials } from './materials';

export class Furniture {
  private rnd = random(101);
  private bookMaterial = new THREE.MeshStandardMaterial({ roughness: .88 });
  constructor(private b: Builder, private m: Materials, private west = false) {}

  rounded(material: THREE.Material, x: number, y: number, z: number, w: number, h: number, d: number, ry = 0) {
    const geo = this.b.geometry('rounded', () => new RoundedBoxGeometry(1, 1, 1, 2, .08));
    this.b.add(geo, material, [x, y, z], [w, h, d], [0, ry, 0]);
  }

  chair(x: number, y: number, z: number, ry = 0) {
    const { b, m } = this;
    const p = (dx: number, dy: number, dz: number) => [x + dx * Math.cos(ry) + dz * Math.sin(ry), y + dy, z - dx * Math.sin(ry) + dz * Math.cos(ry)];
    const box = (mat: THREE.Material, dx: number, dy: number, dz: number, w: number, h: number, d: number) => { const v = p(dx, dy, dz); b.box(mat, v[0], v[1], v[2], w, h, d, ry); };
    this.rounded(m.walnut, x, y + .46, z, .49, .065, .49, ry);
    this.rounded(m.green, x, y + .505, z, .43, .045, .42, ry);
    for (const dx of [-.19, .19]) for (const dz of [-.18, .18]) b.rod(m.walnut, p(dx * 1.22, .025, dz * 1.22), p(dx, .46, dz), .026);
    const arch = b.geometry('chair-back', () => {
      // Sink the uprights into the seat frame and meet the crossbar at its ends.
      const curve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-.216, .46, .17), new THREE.Vector3(-.235, .79, .21),
        new THREE.Vector3(-.225, .93, .23), new THREE.Vector3(0, 1.01, .29),
        new THREE.Vector3(.225, .93, .23), new THREE.Vector3(.235, .79, .21),
        new THREE.Vector3(.216, .46, .17),
      ]);
      return new THREE.TubeGeometry(curve, 24, .026, 6, false);
    });
    b.add(arch, m.walnut, [x, y, z], [1, 1, 1], [0, ry, 0]);
    box(m.walnut, 0, .79, .21, .47, .1, .045);
    const bounds = chairFootprint(x, z, ry);
    b.solid(bounds.x, y + .49, bounds.z, bounds.width, .98, bounds.depth, 'chair');
  }

  cup(x: number, y: number, z: number, ry = 0) {
    const { b, m } = this;
    b.cylinder(m.cream, x, y + .012, z, .105, .024, .105, 20);
    b.cylinder(m.cream, x, y + .074, z, .052, .11, .065, 18);
    b.cylinder(m.coffee, x, y + .131, z, .055, .004, .055, 18);
    const handle = b.geometry('cup-handle', () => new THREE.TorusGeometry(.035, .009, 6, 12));
    b.add(handle, m.cream, [x + .066 * Math.cos(ry), y + .075, z - .066 * Math.sin(ry)], [1, 1, 1], [0, ry, 0]);
  }

  book(x: number, y: number, z: number, ry = .15, open = false) {
    const { b, m } = this;
    if (open) {
      b.box(m.darkWood, x, y + .015, z, .47, .02, .29, ry);
      for (const dx of [-.113, .113]) b.box(m.paper, x + dx * Math.cos(ry), y + .035, z - dx * Math.sin(ry), .215, .025, .27, ry);
      for (let i = 0; i < 8; i++) {
        const dz = -.1 + i * .025;
        b.box(m.oak, x + dz * Math.sin(ry), y + .049, z + dz * Math.cos(ry), .39, .001, .0018, ry);
      }
    } else {
      b.box(m.green, x, y + .026, z, .24, .052, .34, ry);
      b.box(m.paper, x + .006, y + .028, z + .008, .228, .032, .32, ry);
    }
  }

  lamp(x: number, y: number, z: number, height = .45) {
    const { b, m } = this;
    const top = y + height;
    b.cylinder(m.brass, x, y + .025, z, .14, .05, .13, 20);
    b.cylinder(m.brass, x, y + .065, z, .067, .04, .042, 20);
    b.rod(m.brass, [x, y + .04, z], [x, top - .06, z], .018);
    b.rod(m.brass, [x, top - .06, z], [x, top, z - .08], .018);
    const shade = b.geometry('banker-shade', () => {
      const geo = new THREE.CylinderGeometry(.115, .115, .39, 16, 1, false, 0, Math.PI);
      return geo.rotateZ(Math.PI / 2);
    });
    b.add(shade, m.lampGreen, [x, top, z - .06], [1, 1, 1]);
    b.box(m.glow, x, top - .013, z - .065, .33, .016, .16);
    for (const dx of [-.196, .196]) b.sphere(m.brass, x + dx, top + .04, z - .06, .019);
  }

  galleryTable({ x, floor: y, z, radius }: { x: number; floor: number; z: number; radius: number }) {
    const { b, m } = this;
    // Thin brass inlay and a turned pedestal leave both readers legroom.
    b.cylinder(m.walnut, x, y + .771, z, radius, .058, radius, 56);
    b.cylinder(m.brass, x, y + .737, z, radius, .01, radius, 56);
    b.cylinder(m.darkWood, x, y + .707, z, radius - .065, .05, radius, 56);
    b.cylinder(m.black, x, y + .64, z, .095, .084, .285, 24);
    b.cylinder(m.black, x, y + .36, z, .068, .5, .06, 24);
    for (const h of [.15, .575]) b.cylinder(m.brass, x, y + h, z, .079, .028, .079, 24);
    b.cylinder(m.black, x, y + .085, z, .32, .105, .076, 32);
    b.cylinder(m.black, x, y + .023, z, .335, .046, .335, 32);
    b.solidCylinder(x, y + .4, z, radius, .8, 'table');
    for (const side of [-1, 1]) {
      this.chair(x + side * chairOffset(radius * 2), y, z, side * Math.PI / 2);
    }
    this.cup(x + .34, y + .8, z + .175, -.35);
    this.cup(x - .44, y + .8, z + .032, Math.PI);
    this.lamp(x - .205, y + .8, z - .15, .61);
    this.book(x - .045, y + .8, z + .27, Math.PI / 2, true);
  }

  table(x: number, z: number, options: { floor?: number; width?: number; depth?: number; reading?: boolean; chairs?: 2 | 4 } = {}) {
    const { b, m } = this; const y = options.floor ?? 0; const w = options.width ?? 1.35; const d = options.depth ?? .85;
    this.rounded(m.walnut, x, y + .755, z, w, .09, d);
    b.box(m.darkWood, x, y + .64, z, w - .14, .15, d - .14);
    for (const dx of [-w / 2 + .1, w / 2 - .1]) for (const dz of [-d / 2 + .1, d / 2 - .1]) b.box(m.walnut, x + dx, y + .36, z + dz, .065, .72, .065);
    b.solid(x, y + .4, z, w, .8, d, 'table');
    const places = options.chairs === 4 ? [-w / 4, w / 4] : [0];
    for (const dx of places) {
      this.chair(x + dx, y, z - chairOffset(d), Math.PI);
      this.chair(x + dx, y, z + chairOffset(d));
    }
    if (options.chairs === 4) {
      this.cup(x - w / 4, y + .8, z - .19);
      this.cup(x + w / 4, y + .8, z + .19);
      this.book(x - w / 4, y + .8, z + .18, -.13);
    } else {
      this.cup(x + w * .25, y + .8, z + .06);
      this.book(x - w * .18, y + .8, z + .04, -.13, options.reading ?? false);
    }
    if (options.reading) this.lamp(x - w * .31, y + .8, z - .16);
    else {
      b.cylinder(m.brass, x, y + .845, z - .15, .042, .09, .036);
      b.cylinder(m.cream, x, y + .925, z - .15, .026, .09);
      b.sphere(m.glow, x, y + .98, z - .15, .012, .028, .012);
    }
  }

  bookshelf(x: number, y: number, z: number, width: number, height: number, rows = 5) {
    const { b, m } = this; const d = .42;
    b.box(m.darkWood, x, y + height / 2, z - .18, width, height, .08);
    for (const dx of [-width / 2 + .035, width / 2 - .035]) b.box(m.walnut, x + dx, y + height / 2, z, .07, height, d);
    b.box(m.walnut, x, y + height, z + .015, width + .1, .12, d + .08);
    b.box(m.walnut, x, y + .08, z + .015, width + .04, .16, d + .04);
    const colors = ['#4d5541', '#714a37', '#947b52', '#424b4d', '#65403b', '#a39068', '#363f32', '#796e58'];
    for (let row = 0; row < rows; row++) {
      const sy = y + .2 + row * ((height - .3) / rows);
      b.box(m.walnut, x, sy, z + .015, width, .045, d + .035);
      let xx = x - width / 2 + .09;
      while (xx < x + width / 2 - .1) {
        const bw = .045 + this.rnd() * .055;
        const bh = (height - .3) / rows * (.58 + this.rnd() * .31);
        const bz = z + .055 + this.rnd() * .04;
        b.box(this.bookMaterial, xx + bw / 2, sy + .026 + bh / 2, bz, bw - .008, bh, .245, 0, colors[Math.floor(this.rnd() * colors.length)]);
        if (this.rnd() > .25) {
          for (const yy of [.07, bh - .05]) b.box(m.brass, xx + bw / 2, sy + yy, bz + .124, bw * .75, .009, .002);
        }
        xx += bw;
        if (this.rnd() > .94) xx += .09;
      }
    }
    b.solid(x, y + height / 2, z, width, height, d, 'bookcase');
  }

  armchair(x: number, z: number, ry: number) {
    const { b, m } = this; const p = (dx: number, dy: number, dz: number) => [x + dx * Math.cos(ry) + dz * Math.sin(ry), dy, z - dx * Math.sin(ry) + dz * Math.cos(ry)];
    const pad = (dx: number, dy: number, dz: number, w: number, h: number, d: number) => { const v = p(dx, dy, dz); this.rounded(m.green, v[0], v[1], v[2], w, h, d, ry); };
    pad(0, .33, 0, .9, .34, .91); pad(0, .56, -.04, .65, .17, .72);
    pad(0, .87, .33, .88, .71, .23);
    for (const dx of [-.42, .42]) pad(dx, .64, 0, .2, .36, .91);
    for (const dx of [-.32, .32]) for (const dz of [-.32, .32]) { const v = p(dx, .12, dz); b.box(m.walnut, v[0], v[1], v[2], .075, .24, .075, ry); }
    for (const dx of [-.22, .0, .22]) { const v = p(dx, .93, .2); b.sphere(m.brass, v[0], v[1], v[2], .012); }
    // Conservative world-space bounds include the rotated, projecting armrests.
    b.solid(x, .62, z, HEARTH_CHAIR.width, 1.24, HEARTH_CHAIR.depth, 'armchair');
  }

  sign(text: string, subtitle: string, x: number, y: number, z: number, w: number, h: number, ry = 0) {
    const material = new THREE.MeshStandardMaterial({ map: labelTexture(text, subtitle), roughness: .9 });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material);
    mesh.position.set(x, y, z); mesh.rotation.y = ry; this.b.scene.add(mesh);
    return mesh;
  }

  bar() {
    const { b, m } = this;
    const original = () => {
      b.box(m.charcoal, -5.05, .52, .34, .82, 1.04, 4.6);
      b.box(m.walnut, -5.05, 1.085, .34, .99, .12, 4.78);
      b.box(m.brass, -4.627, .96, .34, .018, .025, 4.5);
      for (let z = -1.72; z < 2.6; z += .68) {
        b.box(m.darkWood, -4.63, .52, z, .025, .78, .59);
        b.box(m.charcoal, -4.61, .52, z, .018, .7, .51);
      }
      b.rod(m.brass, [-4.48, .18, -1.8], [-4.48, .18, 2.5], .025);
    };
    if (this.west) b.collection('WestOriginal', original);
    else original();
    b.solid(-5.05, .61, .34, .99, 1.22, 4.78, 'espresso bar');
    b.box(m.charcoal, -6.59, .5, .35, .66, 1, 4.6);
    b.box(m.stone, -6.59, 1.025, .35, .72, .06, 4.7);
    b.solid(-6.59, 1.46, .35, .74, 2.92, 4.7, 'back bar');
    // A panelled cabinet fills the wall beneath the two clerestory windows.
    b.box(m.darkWood, -6.938, 1.99, .35, .115, 1.9, 4.7);
    b.box(m.walnut, -6.63, 2.865, .35, .73, .13, 4.84);
    b.box(m.brass, -6.26, 2.845, .35, .018, .025, 4.77);
    for (const z of [-1.965, -.8, .35, 1.5, 2.665]) {
      b.box(m.walnut, -6.635, 2.28, z, .53, 1.08, .064);
      b.box(m.oak, -6.35, 2.28, z, .045, 1.08, .082);
    }
    for (const y of [1.76, 2.28, 2.79]) {
      b.box(m.walnut, -6.63, y, .35, .57, .065, 4.7);
      b.box(m.glow, -6.4, y - .038, .35, .045, .012, 4.58);
    }
    for (const [i, z] of [-1.38, -.225, .925, 2.08].entries()) {
      for (const [row, y] of [1.7925, 2.3125].entries()) {
        for (let j = -1; j <= 1; j++) {
          const itemZ = z + j * .29;
          if ((i + row) % 3 === 1) {
            this.cup(-6.53, y, itemZ, Math.PI / 2);
          } else {
            const h = .205 + .035 * (j + 1);
            b.cylinder(row === 1 ? m.green : m.cream, -6.55, y + h / 2, itemZ, .094, h);
            b.cylinder(m.brass, -6.55, y + h + .016, itemZ, .099, .032);
            b.box(m.paper, -6.455, y + h * .56, itemZ, .008, .065, .08);
          }
        }
      }
    }
    for (const z of [-1.25, -.18, .89, 1.96]) {
      b.cylinder(m.walnut, -4.08, .77, z, .24, .09);
      b.cylinder(m.black, -4.08, .4, z, .035, .7);
      b.cylinder(m.black, -4.08, .04, z, .21, .05);
      const ring = b.geometry('stool-ring', () => new THREE.TorusGeometry(.16, .014, 6, 16));
      b.add(ring, m.brass, [-4.08, .3, z], [1, 1, 1], [Math.PI / 2, 0, 0]);
      b.solid(-4.08, .4, z, .48, .8, .48, 'bar stool');
    }
    // Espresso machine faces east into the room.
    this.rounded(m.black, -6.47, 1.31, -.6, .48, .51, 1.02);
    b.box(m.brass, -6.21, 1.46, -.6, .03, .12, .94);
    b.box(m.black, -6.16, 1.09, -.6, .21, .05, 1.06);
    for (const z of [-.88, -.34]) { b.cylinder(m.brass, -6.18, 1.29, z, .045, .1); this.cup(-6.13, 1.11, z); }
    for (let j = 0; j < 4; j++) this.cup(-6.45, 1.57, -.96 + j * .235);
    this.sign('CAFÉ & LIBRAIRIE', 'ESPRESSO  ·  CHOCOLAT  ·  THÉ', -6.87, 1.4, 1.04, 1.56, .56, Math.PI / 2);
    this.cup(-5.02, this.west ? 1.145 : 1.15, 1.7);
    const book = () => this.book(-5, 1.15, -.4);
    if (this.west) b.collection('WestOriginal', book);
    else book();
  }

  plant(x: number, y: number, z: number, scale = 1) {
    const { b, m } = this;
    b.cylinder(m.stone, x, y + .2 * scale, z, .22 * scale, .4 * scale, .28 * scale);
    b.solid(x, y + .3 * scale, z, .55 * scale, .6 * scale, .55 * scale, 'planter');
    for (let i = 0; i < 9; i++) {
      const a = i * 2.4; const h = (.65 + this.rnd() * .45) * scale;
      b.rod(m.darkWood, [x, y + .3 * scale, z], [x + Math.cos(a) * .22 * scale, y + h, z + Math.sin(a) * .22 * scale], .012 * scale);
      b.sphere(m.green, x + Math.cos(a) * .27 * scale, y + h, z + Math.sin(a) * .27 * scale, .16 * scale, .065 * scale, .1 * scale);
    }
  }
}
