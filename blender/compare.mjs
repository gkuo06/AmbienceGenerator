import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

// Scientific image comparison requested by the user; source images are never modified.
export async function comparisons(root, profiles) {
  const dir = path.join(root, 'artifacts/phase2b1');
  const alignment = JSON.parse(fs.readFileSync(path.join(dir, 'alignment.json'), 'utf8'));
  for (const [width, height] of profiles) {
    const key = `${width}x${height}`;
    const a = await sharp(path.join(dir, `three-D-${key}.png`)).removeAlpha().raw().toBuffer({ resolveWithObject: true });
    const b = await sharp(path.join(dir, `blender-D-${key}.png`)).removeAlpha().raw().toBuffer({ resolveWithObject: true });
    if ([a, b].some(v => v.info.width !== width || v.info.height !== height || v.info.channels !== 3)) throw new Error('Reference image dimensions disagree');
    const mixed = Buffer.alloc(a.data.length);
    for (let i = 0; i < mixed.length; i++) mixed[i] = Math.round((a.data[i] + b.data[i]) / 2);
    const profile = alignment.profiles.find(p => p.width === width && p.height === height);
    const markers = profile.landmarks.map((p, i) => {
      const [tx, ty] = p.threePixel, [bx, by] = p.blenderPixel;
      return `<circle cx="${tx}" cy="${ty}" r="8" fill="none" stroke="#00ffff" stroke-width="2"/>` +
        `<path d="M${bx - 5} ${by}h10 M${bx} ${by - 5}v10" stroke="#ff50e7" stroke-width="2"/>` +
        `<text x="${tx + 12}" y="${ty - 10}" fill="white" stroke="black" stroke-width="3" paint-order="stroke" font-size="16">${i + 1}: ${p.errorPixels.toFixed(4)} px</text>`;
    }).join('');
    const svg = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"><rect width="${width}" height="36" fill="#111" fill-opacity=".85"/><text x="16" y="24" fill="white" font-family="sans-serif" font-size="16">50% Three.js + 50% Blender · cyan circles: Three.js · magenta crosses: Blender · ${key}</text>${markers}</svg>`);
    await sharp(mixed, { raw: { width, height, channels: 3 } }).composite([{ input: svg }]).png().toFile(path.join(dir, `overlay-D-${key}.png`));
  }
  console.log('Saved alignment overlays for all three aspect ratios');
}
