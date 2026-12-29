import * as THREE from 'three';

export function random(seed = 71) {
  return () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
}

function canvas(size: number) {
  const element = document.createElement('canvas'); element.width = element.height = size;
  return { element, ctx: element.getContext('2d')! };
}

function texture(element: HTMLCanvasElement, repeat = 1) {
  const map = new THREE.CanvasTexture(element);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.repeat.set(repeat, repeat);
  map.anisotropy = 4;
  return map;
}

function woodMap() {
  const { element, ctx } = canvas(512); const rnd = random(12);
  ctx.fillStyle = '#99816a'; ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2100; i++) {
    const y = rnd() * 512;
    ctx.strokeStyle = `rgba(${rnd() > .5 ? '42,24,12' : '245,224,186'},${rnd() * .16})`;
    ctx.lineWidth = .3 + rnd() * 1.5; ctx.beginPath(); ctx.moveTo(0, y);
    ctx.bezierCurveTo(150, y + rnd() * 10, 350, y - rnd() * 8, 512, y + rnd() * 5); ctx.stroke();
  }
  return texture(element);
}

function parquetMap() {
  const { element, ctx } = canvas(1024); const rnd = random(45);
  ctx.fillStyle = '#72503b'; ctx.fillRect(0, 0, 1024, 1024);
  ctx.translate(512, 512); ctx.rotate(Math.PI / 4);
  const u = 25.856;
  function plank(x: number, y: number, vertical: boolean) {
    ctx.save(); ctx.translate(x, y); if (vertical) ctx.rotate(Math.PI / 2);
    const light = 32 + rnd() * 18;
    ctx.fillStyle = `hsl(${29 + rnd() * 8},30%,${light}%)`; ctx.fillRect(.6, .6, u * 4 - 1.2, u - 1.2);
    for (let g = 0; g < 15; g++) {
      ctx.strokeStyle = `rgba(45,25,12,${rnd() * .17})`; ctx.lineWidth = .3 + rnd() * .6;
      const gy = rnd() * u; ctx.beginPath(); ctx.moveTo(1, gy); ctx.bezierCurveTo(u, gy + 1.5, 3 * u, gy - 2, u * 4 - 1, gy); ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(255,220,157,.12)'; ctx.strokeRect(.8, .8, u * 4 - 1.6, u - 1.6); ctx.restore();
  }
  for (let i = -12; i < 12; i++) for (let j = -40; j < 40; j++) {
    const x = (4 * i + j) * u, y = (4 * i - j) * u;
    plank(x, y, false); plank(x + 5 * u, y, true);
  }
  return texture(element, 3);
}

function plasterMap() {
  const { element, ctx } = canvas(256); const rnd = random(82);
  ctx.fillStyle = '#d6c4a8'; ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 11000; i++) {
    ctx.fillStyle = `rgba(${rnd() > .5 ? '255,246,224' : '85,64,42'},${rnd() * .08})`;
    ctx.fillRect(rnd() * 256, rnd() * 256, 1 + rnd() * 3, 1 + rnd() * 3);
  }
  return texture(element, 2);
}

export function rugTexture() {
  const { element, ctx } = canvas(512); const rnd = random(11);
  ctx.fillStyle = '#66443b'; ctx.fillRect(0, 0, 512, 512);
  for (let b = 0; b < 5; b++) { ctx.strokeStyle = b % 2 ? '#ad8863' : '#39483e'; ctx.lineWidth = 6; ctx.strokeRect(12 + b * 8, 12 + b * 8, 488 - b * 16, 488 - b * 16); }
  for (let x = 70; x < 480; x += 46) for (let y = 70; y < 480; y += 46) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI / 4); ctx.strokeStyle = '#ad8863'; ctx.lineWidth = 3; ctx.strokeRect(-10, -10, 20, 20); ctx.restore();
  }
  for (let i = 0; i < 15000; i++) { ctx.fillStyle = `rgba(24,18,12,${rnd() * .3})`; ctx.fillRect(rnd() * 512, rnd() * 512, 1, 2); }
  return texture(element);
}

export function labelTexture(text: string, subtitle = '', bg = '#26332d', ink = '#d7c49b') {
  const element = document.createElement('canvas'); element.width = 1024; element.height = 512;
  const ctx = element.getContext('2d')!; ctx.fillStyle = bg; ctx.fillRect(0, 0, 1024, 512);
  ctx.strokeStyle = ink; ctx.lineWidth = 2; ctx.strokeRect(22, 22, 980, 468);
  ctx.textAlign = 'center'; ctx.fillStyle = ink;
  ctx.font = '52px Georgia'; ctx.fillText(text, 512, subtitle ? 235 : 275);
  if (subtitle) { ctx.font = '24px Georgia'; ctx.fillText(subtitle, 512, 315); }
  return texture(element);
}

export function createMaterials() {
  const wood = woodMap(); const plaster = plasterMap();
  const standard = (color: THREE.ColorRepresentation, roughness = .8, metalness = 0) => new THREE.MeshStandardMaterial({ color, roughness, metalness });
  const materials = {
    walnut: new THREE.MeshStandardMaterial({ color: '#68452d', map: wood, roughness: .48 }),
    oak: new THREE.MeshStandardMaterial({ color: '#be9565', map: wood, roughness: .65 }),
    darkWood: new THREE.MeshStandardMaterial({ color: '#3e2c20', map: wood, roughness: .55 }),
    floor: new THREE.MeshStandardMaterial({ map: parquetMap(), roughness: .64 }),
    plaster: new THREE.MeshStandardMaterial({ color: '#e5d7c0', map: plaster, roughness: .97 }),
    stone: new THREE.MeshStandardMaterial({ color: '#c6b394', map: plaster, roughness: .92 }),
    charcoal: standard('#272f2b', .65), green: standard('#29483c', .92),
    leather: standard('#655040', .9), brass: standard('#aa8150', .32, .58),
    black: standard('#141a19', .65), cream: standard('#dfd1ae', .4),
    paper: standard('#bcb094', .96), coffee: standard('#291a10', .35),
    snow: standard('#bbcfdf', 1), road: standard('#3b4e60', .93),
    roof: standard('#283944'), facade: standard('#607080'),
    glow: new THREE.MeshBasicMaterial({ color: '#ffd69a', toneMapped: false }),
    ember: new THREE.MeshBasicMaterial({ color: '#ed6325', toneMapped: false }),
    soot: new THREE.MeshBasicMaterial({ color: '#1b1814' }),
    amber: new THREE.MeshStandardMaterial({ color: '#bd7632', emissive: '#f9a945', emissiveIntensity: .7, transparent: true, opacity: .75, roughness: .28, side: THREE.DoubleSide }),
    glass: new THREE.MeshStandardMaterial({ color: '#9fc5d5', transparent: true, opacity: .055, roughness: .17, metalness: .1, depthWrite: false, side: THREE.DoubleSide }),
    lampGreen: new THREE.MeshStandardMaterial({ color: '#235d43', roughness: .24, metalness: .1, emissive: '#244f25', emissiveIntensity: .14 }),
    rug: new THREE.MeshStandardMaterial({ map: rugTexture(), roughness: 1 }),
  };
  return materials;
}
export type Materials = ReturnType<typeof createMaterials>;
