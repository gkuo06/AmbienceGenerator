"""Exercise power labels without querying the host or switching any power setting."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import power


class Coverage(unittest.TestCase):
    def label(self, events, supply='Online', codec='utf8'):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            record=dict(createdUTC='2026-12-31T01:00:00Z',powerSupply=supply,
                        end={'now':65000},benchmark={'gaps':{'firstTimestamp':5000}})
            lines=['unrelated output']
            for i,v in enumerate('ABC'):
                lines.append(f'Timing {v} 1 Walk 2026-12-31T01:0{i*2}:01Z')
                (root/(v+'-Walk-1.json')).write_text(json.dumps(record),encoding='utf8')
            log=root/'launch.log'
            log.write_text('\n'.join(lines),encoding=codec)
            with patch('power.events',return_value=events):
                return [v['power'] for v in power.history(root,log)['conditions'].values()]

    def test_normal_and_unknown(self):
        self.assertEqual(self.label([]),['Online']*3)
        self.assertEqual(self.label([],'Unknown'),['Unknown']*3)

    def test_mains_changed_between_trials(self):
        self.assertEqual(self.label([['2026-12-31T01:01:30Z','105','false'],
                                     ['2026-12-31T01:03:40Z','105','true']],codec='utf16'),
                         ['Online','Offline','Online'])

    def test_ac_lost_and_restored_during_trials(self):
        self.assertEqual(self.label([['2026-12-31T01:00:30Z','105','false'],
                                     ['2026-12-31T01:04:20Z','105','true']]),
                         ['Interrupted','Offline','Interrupted'])

    def test_resume_before_next_trial(self):
        self.assertEqual(self.label([['2026-12-31T01:00:11Z','506',''],
                                     ['2026-12-31T01:03:22Z','507','']]),
                         ['Interrupted','Interrupted','Online'])


if __name__=='__main__':
    unittest.main()
