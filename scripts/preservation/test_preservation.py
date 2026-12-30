"""Exercise safety checks on disposable synthetic data, never the cafe."""
import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile

import inventory
import preserve as p


class Safety(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.package = self.root / 'snapshot'
        self.package.mkdir()
        self.dest = self.root / 'restore'
        self.payload = {p.GUIDE: b'guide', 'scripts/preservation/preserve.py': b'tool',
                        '.local/recover/sample.blend': b'packed scene'}

    def build(self, bad_content=False, extra=False):
        entries = [dict(path=key, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
                   for key, data in self.payload.items()]
        manifest = dict(format=p.FORMAT, files=entries)
        raw = p.canonical(manifest)
        p.new_file(self.package / p.INDEX, raw)
        p.new_file(self.package / p.GUIDE, b'guide')
        p.new_file(self.package / p.TOOL, b'tool')
        with zipfile.ZipFile(self.package / p.ZIP, 'x') as z:
            z.writestr(p.INDEX, raw)
            for name, data in self.payload.items():
                z.writestr('project/' + name, b'xxxxx' if bad_content and data == b'guide' else data)
            if extra:
                z.writestr('project/../unexpected', b'extra')
        sums = ''.join(f'{p.digest(self.package / part)}  {part}\n' for part in p.COMPONENTS)
        p.new_file(self.package / p.RECEIPT, sums.encode())
        return manifest

    def test_restore_and_protect_edits(self):
        manifest = self.build()
        p.restore(self.package, self.dest)
        self.assertEqual(p.compare(manifest, self.dest), dict(checked=3, missing=[], changed=[]))
        with (self.dest / p.GUIDE).open('ab') as stream:
            stream.write(b' edit')
        self.assertEqual(p.compare(manifest, self.dest)['changed'], [p.GUIDE])
        with self.assertRaises(ValueError):
            p.restore(self.package, self.dest)
        self.assertEqual((self.dest / p.GUIDE).read_bytes(), b'guide edit')
        self.assertEqual(len(p.compare(manifest, self.root / 'absent', True)['missing']), 3)

    def test_corrupt_archive(self):
        self.build()
        with (self.package / p.ZIP).open('ab') as f:
            f.write(b'corruption')
        with self.assertRaisesRegex(ValueError, 'Checksum failed'):
            p.restore(self.package, self.dest)
        self.assertFalse(self.dest.exists())

    def test_wrong_independent_pin(self):
        self.build()
        with self.assertRaisesRegex(ValueError, 'recorded digest'):
            p.restore(self.package, self.dest, '0' * 64)
        self.assertFalse(self.dest.exists())

    def test_member_hash_even_with_good_outer_checksum(self):
        self.build(bad_content=True)
        data, _ = p.index(self.package, True)
        with self.assertRaisesRegex(ValueError, 'File checksum failed'):
            p.check_archive(self.package, data)

    def test_unlisted_zip_entries(self):
        self.build(extra=True)
        with self.assertRaisesRegex(ValueError, 'unexpected ZIP'):
            p.restore(self.package, self.dest)
        self.assertFalse((self.root / 'unexpected').exists())

    def test_unsafe_paths_and_case_collision(self):
        for name in ('../abc', 'a//b', '.git/config', 'a/..', r'foo\bar', 'C:/x', '/x',
                     'a:alternate', 'a.', 'COM1.json', 'foo/NUL', 'file '):
            with self.subTest(name=name), self.assertRaises(ValueError):
                p.validate_path(name)
        self.payload[p.GUIDE.lower()] = b'duplicate'
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            p.records(self.build())

    def test_selection(self):
        for name in ('.env', '.local/unrelated.jpg', 'src/passwords.json', '.aws/config',
                     'node_modules/data.png', 'blender/source-assets/my-map.png',
                     'blender/authored/a.blend1', 'dist/asset.glb', 'public/assets/fireplace/LICENSES.md'):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            p.new_file(path, b'xyz')
        paths, temp, _ = inventory.walk(self.root)
        self.assertEqual(set(paths), {'blender/source-assets/my-map.png', 'blender/authored/a.blend1',
                                      'public/assets/fireplace/LICENSES.md'})
        self.assertEqual(temp['build and test outputs']['bytes'], 3)


if __name__ == '__main__':
    unittest.main()
