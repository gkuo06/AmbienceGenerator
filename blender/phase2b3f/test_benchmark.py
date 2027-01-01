"""Check the qualification schema without launching Chromium or touching recorded trials."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from benchmark import main_duty, processor, report


class HardwareIdentity(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.machine = dict(cpu='Example CPU', logicalCores=8, ram=1024, browser='dev',
                            productionHash='build', system='os', commit='source')
        self.tasks = dict(mainDutyPct=12.5, metrics={}, last={})

    def test_export_keeps_processor_and_main_duty_separate(self):
        folder = self.root / 'primary'
        folder.mkdir()
        raw = dict(self.machine, mainThread=self.tasks, sourceDirty=True, assetVersion='example',
                   powerSupply='Online', power='test', size=dict(width=1440, height=900),
                   gpuMsPerSecond=540,
                   info=dict(gpu='GPU', hardware=dict(api='WebGL 2'), inventory=dict(extensions=[], bytes=42),
                             quality='balanced', dpr=1, buffer=[1440,900], bodyBytes=170),
                   benchmark=dict(width=1440, height=900, seatedRate=60, elapsedMs=60000, fps=60,
                                  frameMs={}, gpuMs={}, cpuMs={}, drawCalls=1, triangles=2, textures=3, geometries=4),
                   end=dict(runtime=dict(changes=[])))
        (folder / 'B-D-1.json').write_text(json.dumps(raw), encoding='utf8')
        row, = json.loads(report(self.root).read_bytes())['trials']
        self.assertEqual(row['hardware']['cpu'], 'Example CPU')
        self.assertEqual(row['mainDutyPct'], 12.5)
        with self.assertRaises(FileExistsError):
            report(self.root)

    def test_old_measurement_requires_matched_startup_evidence(self):
        raw = dict(self.machine, cpu=self.tasks)
        startup = self.root / 'boot/B-1-fresh.json'
        with self.assertRaises(FileNotFoundError):
            processor(self.root, raw)
        startup.parent.mkdir()
        startup.write_text(json.dumps(self.machine), encoding='utf8')
        self.assertEqual(processor(self.root, raw), 'Example CPU')
        self.assertEqual(main_duty(raw), 12.5)
        for field in ('browser', 'commit', 'system', 'productionHash', 'ram', 'logicalCores'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                processor(self.root, dict(raw, **{field: 'different'}))

    def test_missing_model_is_invalid(self):
        with self.assertRaises(ValueError):
            processor(self.root, dict(self.machine, cpu=''))


if __name__ == '__main__':
    unittest.main()
