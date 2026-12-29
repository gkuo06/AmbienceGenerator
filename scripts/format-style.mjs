import fs from 'node:fs';
import postcss from 'postcss';

const path = 'src/style.css';
const root = postcss.parse(fs.readFileSync(path, 'utf8'));
root.walk(node => {
  let depth = 0;
  for (let parent = node.parent; parent && parent.type !== 'root'; parent = parent.parent) depth++;
  node.raws.before = '\n' + '  '.repeat(depth);
  node.raws.between = node.type === 'decl' ? ': ' : ' ';
  if ('nodes' in node) { node.raws.after = '\n' + '  '.repeat(depth); node.raws.semicolon = true; }
});
root.raws.after = '\n';
fs.writeFileSync(path, root.toString().trimStart());
