import sharp from 'sharp';
import { expect } from '@playwright/test';

// Consecutive antialiased WebGL draws can differ even with motion disabled.
// Count all RGB changes and bound both their area and their average magnitude.
export async function compareFrames(a: Buffer, b: Buffer) {
  const decode = (bytes: Buffer) => sharp(bytes).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  const [before, after] = await Promise.all([decode(a), decode(b)]);
  expect(after.info.width).toBe(before.info.width);
  expect(after.info.height).toBe(before.info.height);
  let different = 0, total = 0, maximum = 0;
  for (let i = 0; i < before.data.length; i += 3) {
    let max = 0;
    for (let c = i; c < i + 3; c++) {
      const delta = Math.abs(before.data[c] - after.data[c]);
      max = Math.max(max, delta);
      total += delta;
    }
    if (max) different++;
    maximum = Math.max(maximum, max);
  }
  const pixels = before.info.width * before.info.height;
  const meanAbsoluteError = total / before.data.length;
  expect(different / pixels).toBeLessThan(.001);
  expect(meanAbsoluteError).toBeLessThan(.01);
  return { pixels, different, meanAbsoluteError, maximum };
}
