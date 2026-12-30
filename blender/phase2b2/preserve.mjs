import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';

const root = process.cwd();
const dir = path.join(root, 'blender/baselines/phase2b1');
const report = path.join(root, 'artifacts/phase2b2/baseline-preservation.json');
const hash = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const walk = base => fs.readdirSync(base, { withFileTypes: true }).flatMap(e => {
  const file = path.join(base, e.name);
  return e.isDirectory() ? walk(file) : [file];
});
if (fs.existsSync(report)) {
  const record = JSON.parse(fs.readFileSync(report, 'utf8'));
  const changed = record.files.filter(f => !fs.existsSync(f.path) || hash(f.path) !== f.sha256);
  if (changed.length) throw new Error('Preserved baseline changed: ' + changed.map(f => f.path).join(', '));
  console.log(`Verified ${record.files.length} preserved baseline files.`);
} else {
  fs.mkdirSync(dir, { recursive: true });
  for (const name of fs.readdirSync('blender/generated')) {
    const source = path.join('blender/generated', name);
    if (!fs.statSync(source).isFile()) continue;
    const dest = path.join(dir, name);
    if (fs.existsSync(dest)) throw new Error('Refusing to replace an existing baseline copy: ' + dest);
    fs.copyFileSync(source, dest, fs.constants.COPYFILE_EXCL);
  }
  const files = [
    ...walk('artifacts/phase2b1'), ...walk('artifacts/phase2a'),
    ...fs.readdirSync('blender/generated').map(n => path.join('blender/generated', n)).filter(p => fs.statSync(p).isFile()),
    ...walk('blender/baselines/phase2b1'),
    ...fs.readdirSync('.').filter(n => /^Winter-Cafe-Technical-Audit-Phase-.*\.pdf$/.test(n)),
  ].map(file => ({ path: file.replaceAll('\\', '/'), bytes: fs.statSync(file).size, sha256: hash(file) }));
  fs.mkdirSync(path.dirname(report), { recursive: true });
  fs.writeFileSync(report, JSON.stringify({ created: new Date().toISOString(), sourceRevision: 'winter-cafe/105c306-rail1', files }, null, 2)+'\n');
  console.log(`Archived the original Blender master and recorded ${files.length} baseline file checksums.`);
}
