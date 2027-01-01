import * as THREE from 'three';
import { Builder } from './builder';
import { GALLERY_TABLES, HALL_TABLES, HEARTH_CHAIR, ROOM, WINDOW_TABLE } from './config';
import type { Materials } from './materials';

export function lighting(b: Builder, m: Materials) {
  const scene = b.scene;
  scene.add(new THREE.HemisphereLight('#e8d6b6', '#5c4937', 1.65));
  const key = new THREE.DirectionalLight('#ffd6a0', 2.3);
  key.position.set(-3.6, 6.45, 3); key.target.position.set(0, 0, -2.4);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: .1, far: 24 });
  key.shadow.bias = -.00035; key.shadow.normalBias = .035; key.shadow.radius = 3;
  scene.add(key, key.target);
  const moon = new THREE.DirectionalLight('#9ebfef', 1.1); moon.position.set(2, 6, 16); moon.target.position.set(0, 2, 0); scene.add(moon, moon.target);

  const pendantShape = [new THREE.Vector2(0, 0), new THREE.Vector2(.21, .015), new THREE.Vector2(.31, .15), new THREE.Vector2(.32, .3), new THREE.Vector2(.23, .45), new THREE.Vector2(.09, .52)];
  const shade = b.geometry('pendant', () => new THREE.LatheGeometry(pendantShape, 24));
  for (const { x, z } of HALL_TABLES) {
    const y = 4.65;
    b.rod(m.black, [x, 6.94, z], [x, y + .52, z], .013);
    b.cylinder(m.brass, x, 6.91, z, .12, .08); b.cylinder(m.brass, x, y + .53, z, .085, .07);
    b.add(shade, m.amber, [x, y, z], [1, 1, 1]);
    b.sphere(m.glow, x, y + .25, z, .095, .14, .095);
    const lamp = new THREE.PointLight('#ffc27a', 33, 9, 2); lamp.position.set(x, y + .1, z); scene.add(lamp);
  }
  const shelfZ = ROOM.galleryBackZ + .62;
  for (const x of [-4.8, 0, 4.8]) {
    b.rod(m.brass, [x, 6.6, shelfZ - .32], [x, 6.55, shelfZ], .018);
    b.box(m.brass, x, 6.56, shelfZ, .56, .08, .12); b.box(m.glow, x, 6.51, shelfZ + .01, .48, .02, .08);
  }
  const gallery = new THREE.PointLight('#ffd29b', 44, 10, 2); gallery.position.set(-1, 5.6, ROOM.galleryEdgeZ - 1.7); scene.add(gallery);
  const bar = new THREE.PointLight('#ffbd71', 18, 6, 2); bar.position.set(-5.6, 2.6, .4); scene.add(bar);
  const fireLight = new THREE.PointLight('#ff9e46', 16, 7, 2); fireLight.position.set(0, .9, -4.9); scene.add(fireLight);
  // Warm light below the gallery balances the naturally shadowed alcove.
  const alcove = new THREE.PointLight('#e7b887', 18, 7, 2); alcove.position.set(0, 2.6, -3.2); scene.add(alcove);
  const fire = makeFire(scene);
  const chairContact = addContactShadows(scene);
  let authored = false, shadows = true;
  fireLight.shadow.mapSize.set(512, 512);
  fireLight.shadow.camera.near = .04; fireLight.shadow.camera.far = 3.5;
  fireLight.shadow.bias = -.0015; fireLight.shadow.normalBias = .014;
  function syncFire() {
    fireLight.castShadow = authored && shadows;
    fireLight.position.set(0, authored ? .67 : .9, authored ? -5.60 : -4.9);
    fireLight.distance = authored ? 3.5 : 7;
    fireLight.color.set(authored ? '#ffb16e' : '#ff9e46');
    fire.flames.forEach((flame, i) => { flame.position.y = fire.heights[i] + (authored ? .055 : 0); });
  }
  return { key, chairContact, fireLight, fire, alcove, moon, fireShadow: fireLight.shadow,
    setAuthoredFireplace(enabled: boolean) { authored = enabled; syncFire(); },
    setQuality(quality: string) { shadows = quality !== 'battery'; syncFire(); },
    update(time: number, reduced: boolean) {
    fire.material.uniforms.uTime.value = reduced ? 12 : time;
    const base = authored ? 2.8 : 16;
    const flicker = Math.sin(time * 7) * .7 + Math.sin(time * 11.3) * .4;
    fireLight.intensity = reduced ? base : base + flicker * (authored ? .3 : 1);
  } };
}

function makeFire(scene: THREE.Scene) {
  const material = new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 } }, transparent: true, depthWrite: false,
    blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: `varying vec2 vUv; varying float vSeed; void main(){vUv=uv; vSeed=modelMatrix[3].x*7.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `uniform float uTime; varying vec2 vUv; varying float vSeed;
      float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
      void main(){float y=vUv.y;float t=uTime*1.7+vSeed;float n=noise(vec2(vUv.x*4.,y*4.-t));
      float center=.5+sin(y*7.-t*2.)*.1*y;float width=(1.-y)*.47;
      float edge=1.-smoothstep(width*.3,width+.03,abs(vUv.x-center)+(n-.5)*.16*y);
      float fade=smoothstep(0.,.12,y)*(1.-smoothstep(.55,1.,y));float a=edge*fade;
      vec3 col=mix(vec3(1.,.19,.015),vec3(1.,.8,.29),pow(edge,3.)*(1.-y));gl_FragColor=vec4(col*1.65,a*.82);}`,
  });
  const geo = new THREE.PlaneGeometry(1, 1);
  const flames: THREE.Mesh[] = [], heights: number[] = [];
  for (let i = 0; i < 9; i++) {
    const flame = new THREE.Mesh(geo, material);
    const height = .57 + Math.sin(i * 23.7) * .18;
    flame.position.set(-.7 + i * .175, .28 + height / 2, -5.47 + Math.sin(i * 5) * .1);
    flame.scale.set(.3 + i % 3 * .045, height, 1); flame.rotation.y = Math.sin(i) * .2; scene.add(flame);
    flames.push(flame); heights.push(flame.position.y);
  }
  return { material, flames, heights };
}

function addContactShadows(scene: THREE.Scene) {
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 64;
  const ctx = canvas.getContext('2d')!; const gradient = ctx.createRadialGradient(32, 32, 5, 32, 32, 32);
  gradient.addColorStop(0, 'rgba(12,8,4,.48)'); gradient.addColorStop(.45, 'rgba(12,8,4,.27)'); gradient.addColorStop(1, 'rgba(12,8,4,0)'); ctx.fillStyle = gradient; ctx.fillRect(0, 0, 64, 64);
  const mat = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(canvas), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1 });
  const geometry = new THREE.PlaneGeometry(1, 1);
  const shadows = [
    ...[...HALL_TABLES, WINDOW_TABLE].map(({ x, z, width }) => [x, 0, z, width + .85, 1.7]),
    ...[HEARTH_CHAIR.x, -HEARTH_CHAIR.x].map(x => [x, .03, HEARTH_CHAIR.z, 1.7, 1.7]),
    ...GALLERY_TABLES.map(({ x, floor, z, radius }) => [x, floor, z, radius * 3.2, radius * 3.2]),
  ];
  let contact: THREE.Mesh | undefined;
  for (const [x, y, z, w, d] of shadows) {
    const mesh = new THREE.Mesh(geometry, mat); mesh.rotation.x = -Math.PI / 2; mesh.position.set(x, y + .006, z); mesh.scale.set(w, d, 1); scene.add(mesh);
    if (x === HEARTH_CHAIR.x && z === HEARTH_CHAIR.z) mesh.name = 'FenContact';
    if (x === -HEARTH_CHAIR.x && z === HEARTH_CHAIR.z) contact = mesh;
  }
  if (!contact) throw new Error('Missing chair shadow');
  return contact;
}
