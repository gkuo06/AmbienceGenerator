"""End-to-end handoffs with two real, disposable Git clones and a simulated sync folder."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import assets
import cli
import core
import exchange as ex
import restore

SCENE = 'blender/authored/next/study.blend'
MAP = 'blender/source-assets/linen.png'
EXTRA = 'blender/authored/next/material.blend'
CAMERA = 'blender/generated/cameras.json'


def put(root, name, data):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def git(root, *args):
    subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True,
                   env=dict(os.environ, GIT_AUTHOR_NAME='Fixture', GIT_AUTHOR_EMAIL='test@example.invalid',
                            GIT_COMMITTER_NAME='Fixture', GIT_COMMITTER_EMAIL='test@example.invalid',
                            GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='commit.gpgsign', GIT_CONFIG_VALUE_0='false'))


class Safety(unittest.TestCase):
    @unittest.skipUnless(os.name == 'nt', 'Windows process guard')
    def test_open_blender_blocks_mutations(self):
        with patch('assets.subprocess.check_output', return_value=b'"blender.exe","321"'):
            with self.assertRaisesRegex(ValueError, 'Save and exit Blender'):
                assets.writers_idle(None)

    def test_publication_never_replaces_an_existing_object(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'object'
            core.save(p, {'first': 1})
            with self.assertRaises(FileExistsError):
                core.save(p, {'second': 2})
            self.assertEqual(core.load(p), {'first': 1})

    def test_rollback_refuses_subsequent_edits(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = put(root, SCENE, b'after interruption')
            stage = root / 'transaction'
            put(stage, 'incoming/' + SCENE, b'new')
            cfg = unittest.mock.Mock(root=root)
            item = dict(before=core.fingerprint(b'old'), after=core.fingerprint(b'new'))
            with self.assertRaisesRegex(ValueError, 'changed during receive'):
                restore.apply_one(cfg, stage, SCENE, item)
            self.assertEqual(path.read_bytes(), b'after interruption')

    def test_three_way_conflicting_deletion_and_equal_add(self):
        def files(value):
            return {} if value is None else {SCENE: {'sha256': value}}
        for values, classification in [
                (('a', 'a', 'a'), 'unchanged'), (('a', 'b', 'a'), 'localOnly'),
                (('a', 'a', 'b'), 'remoteOnly'), ((None, 'b', 'b'), 'identical'),
                (('a', 'b', None), 'conflicts'), (('a', None, 'b'), 'conflicts')]:
            with self.subTest(values=values):
                self.assertEqual(assets.compare(*map(files, values))[classification], [SCENE])


class Handoff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.lab = Path(cls.tmp.name).resolve()
        origin = cls.lab / 'origin.git'
        seed = cls.lab / 'seed'
        seed.mkdir()
        git(seed, 'init', '-b', 'main')
        put(seed, '.gitignore', b'blender/authored/\nblender/source-assets/\nblender/generated/\n'
            b'artistic-assets/\n.local/\nextras/\ndist/\nnode_modules/\n')
        put(seed, 'readme.md', b'base\n')
        put(seed, 'public/asset.glb', b'tracked')
        git(seed, 'add', '.')
        git(seed, 'commit', '-m', 'initial')
        git(cls.lab, 'clone', '--bare', str(seed), str(origin))
        for user in ('alice', 'bob'):
            git(cls.lab, 'clone', str(origin), user)

    def setUp(self):
        self.d = self.lab / core.uid()
        self.a = self.d / 'Users/alice/source'
        self.b = self.d / 'Users/bob/source'
        self.x = self.d / 'SimulatedDrive/Exchange'
        for root, user in [(self.a, 'alice'), (self.b, 'bob')]:
            shutil.copytree(self.lab / user, root)
        # No system OneDrive, live Blender process or network remote participates in the test.
        for mock in (patch('core.accounts', return_value=[self.x.parent]),
                     patch('assets.writers_idle'), patch('cli.version', return_value='Blender fixture')):
            mock.start()
            self.addCleanup(mock.stop)
        for root in (self.a, self.b):
            self.call(root, 'init', '--exchange', str(self.x), '--computer', root.parent.name,
                      '--vault', str(root.parent / 'backups'))
        put(self.a, SCENE, b'first')
        put(self.a, MAP, b'linen')
        put(self.a, CAMERA, b'camera')

    def cfg(self, root):
        return core.Settings(root, root.parent / 'settings')

    def call(self, root, *args):
        stream = io.StringIO()
        with redirect_stdout(stream):
            cli.execute(cli.parser().parse_args(args), root, root.parent / 'settings')
        return stream.getvalue()

    def start(self):
        self.call(self.a, 'send', '--baseline')
        self.call(self.b, 'receive')

    def accepted(self, root):
        return core.load(self.cfg(root).accepted)['manifest']

    def test_init_dry_runs_and_portable_paths(self):
        self.assertFalse(self.x.exists())
        self.call(self.a, 'send', '--dry-run', '--baseline')
        self.assertFalse(self.x.exists())
        self.call(self.a, 'send', '--baseline')
        self.call(self.b, 'receive', '--dry-run')
        self.assertFalse((self.b / SCENE).exists())
        self.assertFalse(self.cfg(self.b).accepted.exists())
        data = self.accepted(self.a)
        self.assertNotIn(str(self.d), json.dumps(data))
        self.assertEqual(set(data['files']), {SCENE, MAP, CAMERA})
        self.call(self.b, 'receive')
        self.assertEqual((self.b / SCENE).read_bytes(), b'first')
        self.assertEqual(self.accepted(self.b), data)
        self.assertEqual(ex.receipts(self.cfg(self.a), data), ['bob'])
        self.assertIn('"readyForDevelopment": true', self.call(self.b, 'status'))
        self.call(self.b, 'verify')

    def test_dedup_noop_single_edit_new_master_and_reverse(self):
        put(self.a, EXTRA, b'first')
        self.start()
        self.assertEqual(len(list((self.x / 'Objects').glob('*/*'))), 3)
        self.assertIn('No changes', self.call(self.a, 'send'))
        self.assertEqual(len(list((self.x / 'Handoffs').glob('*.json'))), 1)
        put(self.b, SCENE, b'changed')
        self.call(self.b, 'send')
        self.assertEqual(len(list((self.x / 'Objects').glob('*/*'))), 4)
        with self.assertRaisesRegex(ValueError, 'Incoming handoff'):
            self.call(self.a, 'send')
        self.call(self.a, 'receive')
        self.assertEqual((self.a / SCENE).read_bytes(), b'changed')
        put(self.a, 'blender/authored/future/edition.blend', b'new')
        self.call(self.a, 'send')
        self.call(self.b, 'receive')
        self.assertEqual((self.b / 'blender/authored/future/edition.blend').read_bytes(), b'new')

    def test_rename_and_delete_retained_without_resurrection(self):
        self.start()
        (self.a / SCENE).rename(self.a / EXTRA)
        (self.a / MAP).unlink()
        output = self.call(self.a, 'send')
        self.assertIn('renamed', output)
        self.assertIn(MAP, output)
        self.call(self.b, 'receive')
        for name in (SCENE, EXTRA, MAP):
            self.assertTrue((self.b / name).exists())
        self.assertIn('No changes', self.call(self.b, 'send'))
        self.call(self.b, 'verify')

    def test_conflict_preserves_both_and_requires_explicit_choice(self):
        self.start()
        put(self.b, SCENE, b'laptop')
        put(self.a, SCENE, b'desktop')
        put(self.a, MAP, b'ink')
        self.call(self.a, 'send')
        with self.assertRaisesRegex(ValueError, 'resolve'):
            self.call(self.b, 'receive')
        self.assertEqual((self.b / SCENE).read_bytes(), b'laptop')
        self.assertEqual((self.b / MAP).read_bytes(), b'linen')
        self.assertTrue(any(p.read_bytes() == b'laptop' for p in self.cfg(self.b).stage.glob('*/original/' + SCENE)))
        self.assertTrue(any(p.read_bytes() == b'desktop' for p in self.cfg(self.b).stage.glob('*/incoming/' + SCENE)))
        self.call(self.b, 'receive', '--resolve', 'incoming', '--handoff', self.accepted(self.a)['id'])
        self.assertEqual((self.b / SCENE).read_bytes(), b'desktop')

    def test_local_only_identical_and_missing(self):
        self.start()
        put(self.b, SCENE, b'local')
        put(self.a, MAP, b'same')
        put(self.b, MAP, b'same')
        self.call(self.a, 'send')
        self.call(self.b, 'receive')
        self.assertEqual((self.b / SCENE).read_bytes(), b'local')
        self.assertEqual(ex.receipts(self.cfg(self.a), self.accepted(self.a)), [])
        (self.b / MAP).unlink()
        with self.assertRaisesRegex(ValueError, 'Required files absent'):
            self.call(self.b, 'receive')
        self.call(self.b, 'receive', '--restore-missing')
        self.assertEqual((self.b / MAP).read_bytes(), b'same')

    def test_divergence_is_never_ordered_by_clock(self):
        self.start()
        base = self.accepted(self.a)
        cfg = self.cfg(self.a)
        for machine in (self.a, self.b):
            m = ex.make_manifest(self.cfg(machine), base, base['files'], base['id'], 'new', 'fixture')
            ex.publish_handoff(cfg, m)
        with self.assertRaisesRegex(ValueError, 'Divergent'):
            self.call(self.b, 'receive')

    def test_missing_object_placeholder_corruption_and_retry(self):
        self.call(self.a, 'send', '--baseline')
        m = self.accepted(self.a)
        p = ex.object_path(self.cfg(self.b), m['files'][SCENE]['sha256'])
        p.unlink()
        with self.assertRaisesRegex(ValueError, 'Incomplete transfer'):
            self.call(self.b, 'receive')
        p.write_bytes(b'wrong')
        with self.assertRaisesRegex(ValueError, 'Corrupted object'):
            self.call(self.b, 'receive')
        p.write_bytes(b'first')
        with patch('exchange.placeholder', side_effect=lambda x: x == p):
            with self.assertRaisesRegex(ValueError, 'placeholder'):
                self.call(self.b, 'receive')
        self.assertFalse((self.b / MAP).exists())
        self.assertFalse(self.cfg(self.b).accepted.exists())
        self.call(self.b, 'receive', '--hydrate')

    def test_interrupted_send_can_finish_only_the_same_verified_manifest(self):
        self.start()
        put(self.a, SCENE, b'next')
        save = core.save
        def interrupt(path, value, **kwargs):
            if path.parent.name == 'Handoffs':
                raise RuntimeError('simulated loss of power')
            save(path, value, **kwargs)
        with patch('exchange.save', side_effect=interrupt), self.assertRaises(RuntimeError):
            self.call(self.a, 'send')
        with self.assertRaisesRegex(ValueError, 'Incomplete transfer'):
            self.call(self.b, 'status')
        before = set((self.x / 'Manifests').glob('*.json'))
        self.call(self.a, 'send')
        self.assertEqual(before, set((self.x / 'Manifests').glob('*.json')))
        self.call(self.b, 'receive')
        self.assertEqual((self.b / SCENE).read_bytes(), b'next')

    def test_torn_publication_and_parent_gap(self):
        self.call(self.a, 'send', '--baseline')
        record = next((self.x / 'Handoffs').glob('*.json'))
        raw = record.read_bytes()
        record.unlink()
        with self.assertRaisesRegex(ValueError, 'No completed'):
            self.call(self.b, 'receive')
        record.write_bytes(raw)
        put(self.a, SCENE, b'new')
        self.call(self.a, 'send')
        record.unlink()
        with self.assertRaisesRegex(ValueError, 'parent|Incomplete transfer'):
            self.call(self.b, 'receive')
        record.write_bytes(raw)
        (self.x / 'Manifests' / record.name).unlink()
        with self.assertRaisesRegex(ValueError, 'Incomplete transfer'):
            self.call(self.b, 'receive')

    def test_interrupted_restore_and_rollback(self):
        self.start()
        original = self.accepted(self.b)
        put(self.a, SCENE, b'next')
        put(self.a, EXTRA, b'added')
        put(self.a, MAP, b'ink')
        self.call(self.a, 'send')
        real = restore.apply_one
        def interrupted(*args):
            real(*args)
            if args[2] == SCENE:
                raise RuntimeError('simulated interruption')
        with patch('restore.apply_one', side_effect=interrupted):
            with self.assertRaisesRegex(RuntimeError, 'simulated'):
                self.call(self.b, 'receive')
        self.assertEqual(self.accepted(self.b), original)
        self.assertEqual((self.b / SCENE).read_bytes(), b'next')
        with self.assertRaisesRegex(ValueError, 'Interrupted'):
            self.call(self.b, 'receive')
        self.call(self.b, 'rollback')
        self.assertFalse((self.b / EXTRA).exists())
        self.assertEqual((self.b / SCENE).read_bytes(), b'first')
        self.call(self.b, 'receive')
        self.assertEqual((self.b / MAP).read_bytes(), b'ink')

    def test_git_revision_mismatch_unpushed_dirty_and_opt_in_fast_forward(self):
        self.start()
        put(self.b, 'readme.md', b'dirty')
        with self.assertRaisesRegex(ValueError, 'readme.md'):
            self.call(self.b, 'receive')
        put(self.b, 'readme.md', (self.a / 'readme.md').read_bytes())
        # Point just this pair at a private bare fixture. No external push is possible.
        origin = self.d / 'standalone.git'
        git(self.d, 'clone', '--bare', str(self.lab / 'seed'), str(origin))
        for root in (self.a, self.b):
            git(root, 'remote', 'set-url', 'origin', str(origin))
            self.cfg(root).accepted.unlink()
        self.x = self.d / 'SimulatedDrive/second'
        for root in (self.a, self.b):
            self.call(root, 'init', '--exchange', str(self.x))
        self.start()
        put(self.a, 'readme.md', b'next')
        git(self.a, 'add', '.')
        git(self.a, 'commit', '-m', 'next')
        with self.assertRaisesRegex(ValueError, 'unpushed'):
            self.call(self.a, 'send')
        git(self.a, 'push', str(origin), 'main')
        git(self.a, 'fetch', 'origin')
        self.call(self.a, 'send')
        with self.assertRaisesRegex(ValueError, 'Git revision mismatch'):
            self.call(self.b, 'receive')
        self.call(self.b, 'receive', '--ff-only')
        self.assertEqual((self.b / 'readme.md').read_bytes(), b'next')

    def test_unsafe_paths_and_tracked_destinations(self):
        cfg = self.cfg(self.a)
        for name in ('../a.blend', '/', 'C:/a.blend', 'blender/authored/../bad.blend',
                     'blender/authored/AUX.jpg', 'blender/authored/a:.png', 'blender/authored/a. /b.jpg',
                     '.git/config', 'public/asset.glb', 'blender/authored/keys.pem',
                     'blender/authored/.env', 'blender/authored/a\\b.png',
                     'blender/authored/.git/b.png', 'blender/authored/passwords.json'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                assets.check_destinations(cfg, [name])
        with self.assertRaises(ValueError):
            assets.check_destinations(cfg, [SCENE, SCENE.upper()])
        put(self.a, EXTRA, b'tracked')
        git(self.a, 'add', '-f', EXTRA)
        with self.assertRaisesRegex(ValueError, 'Tracked'):
            assets.check_destinations(cfg, [EXTRA])
        with self.assertRaisesRegex(ValueError, 'separate'):
            core.Settings(self.a, self.d / 'bad', dict(exchange=str(self.a / 'cloud')))
        with patch('core.accounts', return_value=[self.a.parent]), self.assertRaisesRegex(ValueError, 'OneDrive'):
            self.cfg(self.a)

    def test_secret_conflict_temp_and_unclassified_files(self):
        for name in ('blender/authored/credentials.json', 'blender/authored/study-alice.blend',
                     'blender/authored/study.blend.lock', 'blender/authored/previews/draft.png',
                     'node_modules/huge.blend', 'dist/output.glb', '.local/3b-isolated/project.blend'):
            put(self.a, name, b'never')
        put(self.a, 'extras/edition.blend', b'edition')
        with self.assertRaisesRegex(ValueError, 'uncovered'):
            self.call(self.a, 'send', '--baseline')
        self.call(self.a, 'init', '--include', 'extras/*')
        self.call(self.a, 'send', '--baseline')
        self.assertEqual(set(self.accepted(self.a)['files']), {SCENE, CAMERA, MAP, 'extras/edition.blend'})

    def test_unsafe_completed_manifest_cannot_touch_git_or_source(self):
        self.call(self.a, 'send', '--baseline')
        cfg = self.cfg(self.a)
        current = self.accepted(self.a)
        forged = {'../escape.blend': current['files'][SCENE]}
        bad = ex.make_manifest(cfg, current, forged, current['id'], 'future', 'fixture')
        ex.publish_handoff(cfg, bad)
        with self.assertRaisesRegex(ValueError, 'Unsafe path'):
            self.call(self.b, 'receive')
        self.assertFalse((self.b.parent / 'escape.blend').exists())
        self.assertFalse((self.b / SCENE).exists())

    def test_rollback_will_not_erase_work_done_after_interruption(self):
        self.call(self.a, 'send', '--baseline')
        real = restore.apply_one
        def interrupt(*args):
            real(*args)
            raise RuntimeError('interrupted')
        with patch('restore.apply_one', side_effect=interrupt), self.assertRaises(RuntimeError):
            self.call(self.b, 'receive')
        changed = put(self.b, SCENE, b'saved after crash')
        with self.assertRaisesRegex(ValueError, 'Edited since interruption'):
            self.call(self.b, 'rollback')
        self.assertEqual(changed.read_bytes(), b'saved after crash')

    def test_working_master_new_audio_and_configured_optional_data(self):
        put(self.a, 'artistic-assets/audio/room.flac', b'synthetic')
        put(self.a, 'artistic-assets/movies/window.mp4', b'synthetic2')
        self.call(self.a, 'init', '--optional', '*.mp4')
        self.start()
        self.assertEqual((self.b / 'artistic-assets/audio/room.flac').read_bytes(), b'synthetic')
        self.assertEqual(self.accepted(self.a)['files']['artistic-assets/movies/window.mp4']['classification'],
                         'optional')
        put(self.b, SCENE, b'edited')
        self.call(self.b, 'send')
        self.assertEqual(self.accepted(self.b)['files']['artistic-assets/movies/window.mp4']['classification'],
                         'optional')

    def test_corrupted_manifest_and_wrong_project(self):
        self.call(self.a, 'send', '--baseline')
        m = self.accepted(self.a)
        path = self.x / 'Manifests' / (m['id'] + '.json')
        path.write_bytes(core.encode({**m, 'computer': 'tampered'}))
        with self.assertRaisesRegex(ValueError, 'Manifest hash'):
            self.call(self.b, 'receive')
        path.write_bytes(core.encode(m))
        git(self.b, 'remote', 'set-url', 'origin', str(self.d / 'elsewhere.git'))
        with self.assertRaisesRegex(ValueError, 'Wrong project'):
            self.call(self.b, 'receive')

    def test_changing_asset_aborts_publication(self):
        real = ex.prepare_objects
        def mutate(cfg, files):
            real(cfg, files)
            put(self.a, SCENE, b'updated during copy')
        with patch('exchange.prepare_objects', side_effect=mutate):
            with self.assertRaisesRegex(ValueError, 'changed'):
                self.call(self.a, 'send', '--baseline')
        self.assertFalse(list((self.x / 'Handoffs').glob('*.json')))

    def test_links_low_space_offline_and_protected_replacement(self):
        cfg = self.cfg(self.a)
        path = self.a / SCENE
        os.link(path, self.a / EXTRA)
        with self.assertRaisesRegex(ValueError, 'hard link'):
            assets.snapshot(cfg)
        (self.a / EXTRA).unlink()
        with patch('cli.space', return_value=1), self.assertRaisesRegex(ValueError, 'space'):
            self.call(self.a, 'send', '--baseline')
        with patch('cli.remote_head', side_effect=ValueError('offline')), self.assertRaisesRegex(ValueError, 'offline'):
            self.call(self.a, 'send', '--baseline')
        self.assertFalse(self.x.exists())
        self.call(self.a, 'send', '--baseline')
        put(self.b, SCENE, b'personal edit')
        with patch('assets.protected', return_value=({SCENE: core.fingerprint(b'first')}, 'release')):
            with self.assertRaisesRegex(ValueError, 'Protected artwork'):
                self.call(self.b, 'receive', '--resolve', 'incoming', '--handoff', self.accepted(self.a)['id'])
        self.assertEqual((self.b / SCENE).read_bytes(), b'personal edit')


if __name__ == '__main__':
    unittest.main(verbosity=2)
