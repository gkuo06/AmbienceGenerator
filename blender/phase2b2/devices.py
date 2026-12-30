"""Benchmark actual Cycles CPU / oneAPI renders in separate background processes."""
import bpy
import sys
import json
import time
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--device', choices=['CPU', 'ONEAPI', 'CUDA', 'OPTIX'], required=True)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
root = Path(__file__).resolve().parents[2]
out = root / 'artifacts/phase2b2/devices'
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root / 'blender/baselines/phase2b1/winter-cafe-master.blend'))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.resolution_x = 480
scene.render.resolution_y = 300
scene.render.resolution_percentage = 100
scene.render.threads_mode = 'FIXED'
scene.render.threads = 12
scene.cycles.samples = 16
scene.cycles.use_adaptive_sampling = False
scene.cycles.use_denoising = True
scene.cycles.seed = 22
scene.cycles.max_bounces = 6
prefs = bpy.context.preferences.addons['cycles'].preferences
if args.device != 'CPU':
    prefs.compute_device_type = args.device
prefs.refresh_devices()
for d in prefs.devices:
    d.use = d.type == args.device
scene.cycles.device = 'CPU' if args.device == 'CPU' else 'GPU'
record = {'version': bpy.app.version_string, 'device': args.device, 'resolution': [480,300],
          'samples': 16, 'threads': 12, 'bounces': 6,
          'devices': [{'name': d.name, 'type': d.type, 'enabled': d.use} for d in prefs.devices], 'renders': []}
try:
    for run in range(2):
        scene.render.filepath = str(out / f'{args.device}-{run}.png')
        start = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        record['renders'].append({'run': run, 'seconds': time.perf_counter()-start})
        (out / f'{args.device}.json').write_text(json.dumps(record, indent=2))
    record['passed'] = True
except Exception as exc:
    record.update(passed=False, error=str(exc))
finally:
    (out / f'{args.device}.json').write_text(json.dumps(record, indent=2))
print('CYCLES_DEVICE_RESULT', json.dumps(record))
if not record.get('passed'):
    raise RuntimeError(record.get('error', 'Cycles render failed'))
