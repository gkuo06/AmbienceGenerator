import { createServer } from 'vite';
import { chromium } from '@playwright/test';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const generated = path.join(root, 'blender/generated');
const reports = path.join(root, 'artifacts/phase2b1');
const action = process.argv[2] ?? 'all';
const profiles = [[1440, 900], [1920, 1080], [2560, 1080]];
fs.mkdirSync(generated, { recursive: true });
fs.mkdirSync(reports, { recursive: true });
const save = (name, data) => fs.writeFileSync(name, JSON.stringify(data, null, 2) + '\n');

function blenderPath() {
  if (process.env.BLENDER_PATH) {
    if (!fs.existsSync(process.env.BLENDER_PATH)) throw new Error('BLENDER_PATH does not exist');
    return process.env.BLENDER_PATH;
  }
  const lookup = spawnSync(process.platform === 'win32' ? 'where.exe' : 'which', ['blender'], { encoding: 'utf8', windowsHide: true });
  const found = lookup.stdout?.trim().split(/\r?\n/)[0];
  if (found && fs.existsSync(found)) return found;
  if (process.platform === 'win32') {
    const base = path.join(process.env.ProgramFiles ?? 'C:/Program Files', 'Blender Foundation');
    if (fs.existsSync(base)) {
      const dirs = fs.readdirSync(base).sort((a, b) => b.localeCompare(a, undefined, { numeric: true }));
      for (const dir of dirs) {
        const candidate = path.join(base, dir, 'blender.exe');
        if (fs.existsSync(candidate)) return candidate;
      }
    }
  }
  const mac = '/Applications/Blender.app/Contents/MacOS/Blender';
  if (fs.existsSync(mac)) return mac;
  throw new Error('Blender not found. Set BLENDER_PATH to the Blender executable.');
}

function runBlender(command) {
  const binary = blenderPath();
  const config = path.join(generated, 'config');
  const extensions = path.join(generated, 'extensions');
  fs.mkdirSync(config, { recursive: true });
  fs.mkdirSync(extensions, { recursive: true });
  console.log(`Blender ${command}: ${binary}`);
  const result = spawnSync(binary, ['--background', '--factory-startup', '--python-exit-code', '1', '--python',
    path.join(root, 'blender/scene.py'), '--', command, '--root', root], {
    cwd: root, stdio: 'inherit', windowsHide: true,
    env: { ...process.env, BLENDER_USER_CONFIG: config, BLENDER_USER_EXTENSIONS: extensions },
  });
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error(`Blender ${command} failed (${result.status})`);
}

async function exportWorld() {
  // Private server is closed after export; no production entry or ongoing helper process.
  const server = await createServer({ configFile: false, root, logLevel: 'error', server: { host: '127.0.0.1', port: 0, strictPort: false } });
  let browser;
  try {
    await server.listen();
    const address = server.httpServer.address();
    browser = await chromium.launch({ headless: true, channel: 'chromium', args: process.platform === 'win32' ? ['--use-angle=d3d11'] : [] });
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(`http://127.0.0.1:${address.port}/blender/export.html`);
    await page.waitForFunction(() => !!window.__blender, null, { timeout: 90000 });
    for (const [width, height] of profiles) {
      const key = `${width}x${height}`;
      const data = await page.evaluate(([w, h]) => window.__blender.capture(w, h), [width, height]);
      fs.writeFileSync(path.join(reports, `three-D-${key}.png`), Buffer.from(data.png.split(',')[1], 'base64'));
      save(path.join(generated, `cameras-${key}.json`), data.cameras);
      save(path.join(reports, `three-landmarks-${key}.json`), data.landmarks);
      if (width === 1440) save(path.join(generated, 'cameras.json'), data.cameras);
    }
    const data = await page.evaluate(() => window.__blender.exportScene());
    fs.writeFileSync(path.join(generated, 'cafe.glb'), Buffer.from(data.base64, 'base64'));
    save(path.join(generated, 'manifest.json'), data.manifest);
    const metadata = { revision: data.manifest.revision, browser: browser.version(), profiles, objects: data.manifest.objects.length,
      triangles: data.manifest.objects.reduce((n, o) => n + o.triangles, 0), collidersExcluded: data.manifest.colliderCountNotExported,
      excluded: data.manifest.excluded, glbBytes: fs.statSync(path.join(generated, 'cafe.glb')).size, errors };
    save(path.join(reports, 'export.json'), metadata);
    if (errors.length) throw new Error(errors.join('\n'));
    console.log(`Exported ${metadata.objects} mesh objects, ${metadata.triangles} triangles, ${metadata.glbBytes} bytes`);
  } finally { await browser?.close(); await server.close(); }
}

async function main() {
  if (action === 'all' || action === 'probe') runBlender('probe');
  if (action === 'all' || action === 'export') await exportWorld();
  if (action === 'all' || action === 'build') runBlender('build');
  if (action === 'cameras') runBlender('cameras');
  if (action === 'all' || action === 'render') runBlender('render');
  if (action === 'all' || action === 'verify') {
    runBlender('verify');
    const { comparisons } = await import('./compare.mjs');
    await comparisons(root, profiles);
  }
  if (!['all', 'probe', 'export', 'build', 'cameras', 'render', 'verify'].includes(action)) throw new Error(`Unknown pipeline action: ${action}`);
}
await main();
