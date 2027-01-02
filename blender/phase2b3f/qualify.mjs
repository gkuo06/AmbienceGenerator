// Match scripts/handoff/run.mjs without loading its command dispatcher.
// Locate a real Python 3.11+ interpreter even on Blender-only Windows installs.
import { existsSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const env = process.env;
const args = process.argv.slice(2);
const west = args[0] === '--west';
if (west) args.shift();
const script = west ? join(here, '..', 'phase2b3g1', 'benchmark.py') : join(here, 'benchmark.py');
function subfolders(path, prefix = '') {
  return existsSync(path) ? readdirSync(path).filter(n => n.startsWith(prefix))
    .sort((a, b) => b.localeCompare(a, 'en', {numeric: true})).map(n => join(path, n)) : [];
}
const candidates = [];
if (env.WINTERCAFE_PYTHON) candidates.push([env.WINTERCAFE_PYTHON]);
else {
  const installs = env.BLENDER_PATH ? [dirname(env.BLENDER_PATH)] : [];
  if (env.ProgramFiles) installs.push(...subfolders(join(env.ProgramFiles, 'Blender Foundation'), 'Blender '));
  for (const install of installs) {
    for (const folder of subfolders(install)) {
      const exe = join(folder, 'python', 'bin', 'python.exe');
      if (existsSync(exe)) candidates.push([exe]);
    }
  }
  if (process.platform === 'win32') candidates.push(['py', '-3']);
  candidates.push(['python3'], ['python']);
}
for (const [exe, ...prefix] of candidates) {
  const probe = spawnSync(exe, [...prefix, '-I', '-B', '-c', 'import sys; sys.exit(sys.version_info < (3,11))'],
    {stdio: 'ignore', timeout: 5000});
  if (probe.status !== 0) continue;
  const result = spawnSync(exe, [...prefix, '-B', '-X', 'utf8', script, ...args],
    {stdio: 'inherit', cwd: join(here, '..', '..')});
  if (result.error) console.error(result.error.message);
  process.exit(result.status ?? 1);
}
console.error('Python 3.11+ required. Set WINTERCAFE_PYTHON to its full executable path.');
process.exit(2);
