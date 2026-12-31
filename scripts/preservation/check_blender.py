"""Run with Blender in background, auto-execution disabled. No scene or evidence saves."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import struct
import sys

import bpy

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / 'blender/phase2b3b'
sys.path.insert(0, str(CODE))
import preflight as phase


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_gltf():
    path = phase.SRC / 'croissant_2k.gltf'
    data = phase.read(path)
    links = []
    for item in data['images'] + data['buffers']:
        target = (path.parent / item['uri']).resolve()
        check(target.is_relative_to(ROOT) and target.is_file(), 'Missing glTF sidecar')
        if 'byteLength' in item:
            check(target.stat().st_size == item['byteLength'], 'Wrong glTF buffer size')
        links.append(target.relative_to(ROOT).as_posix())
    runtime = ROOT / 'public/assets/fireplace/fireplace-v1.glb'
    with runtime.open('rb') as stream:
        magic, version, length, size, kind = struct.unpack('<4sIII4s', stream.read(20))
        check((magic, version, length, kind) == (b'glTF', 2, runtime.stat().st_size, b'JSON'), 'Bad GLB header')
        glb = json.loads(stream.read(size))
    stats = phase.read(ROOT / 'artifacts/phase2b2/runtime-optimized.json')
    check(len(glb['images']) == stats['imageCount'] and all('bufferView' in i for i in glb['images'])
          and all('uri' not in b for b in glb['buffers']), 'External or missing runtime payload')
    return dict(importSidecars=links, runtimeEmbeddedImages=len(glb['images']))


def inspect():
    check(__debug__ and phase.ROOT == ROOT, 'Run with assertions enabled and local project scripts')
    os.environ.pop('CAFE_3B_COPY', None)
    assets = phase.read(phase.OUT / 'asset-manifest.v1.json')
    saved = phase.read(phase.OUT / 'master-check.json')
    version = '.'.join(str(n) for n in bpy.app.version)
    check(version == assets['blender'], f"Expected Blender {assets['blender']}, got {version}")
    # Reuse the authored verification logic, redirecting its sole JSON write to memory.
    captured = {}

    def capture(path, body):
        check(path == phase.OUT / 'master-check.json' and not captured, 'Unexpected evidence write')
        captured.update(body)

    original = phase.save
    phase.save = capture
    try:
        runpy.run_path(str(CODE / 'verify.py'))
    finally:
        phase.save = original
    check(captured == saved, 'Reopened scene differs from master-check.json: ' +
          str([k for k in captured.keys() | saved.keys() if captured.get(k) != saved.get(k)]))
    check(Path(bpy.data.filepath).resolve() == phase.AUTH / saved['master'], 'Wrong master open')
    rig = hashlib.sha256(json.dumps(phase.capture(bpy.context.scene), sort_keys=True).encode()).hexdigest()
    check(rig == phase.read(phase.OUT / 'preflight.json')['rig'], 'Camera, light or color state changed')
    check(saved['authoredDigest'] == phase.read(phase.OUT / 'rebuild-check.json')['geometry'],
          'Reconstruction geometry mismatch')
    missing = list(bpy.utils.blend_paths(absolute=True, packed=False))
    check(not missing, f'Unexpected unpacked dependencies: {missing}')
    decoded = {}
    for img in bpy.data.images:
        if img.source != 'FILE':
            continue
        check(img.packed_file is not None and min(img.size) > 0 and len(img.pixels) > 0,
              f'Cannot read packed image {img.name}')
        decoded[img.name] = dict(pixels=list(img.size), bytes=img.packed_file.size,
                                 fileBacked=bool(img.filepath),
                                 sha256=hashlib.sha256(img.packed_file.data).hexdigest())
    # The historic record counts distinct path-backed images. Internal glTF images
    # have empty filepaths but must decode from the blend as well.
    file_images = {entry['sha256'] for entry in decoded.values() if entry['fileBacked']}
    check(len(file_images) == saved['packed'], 'File-backed image count drift')
    return dict(blender=version, master=saved['master'], sha256=saved['sha256'],
                requiredSourceFiles=len(assets['base']) + len(assets['inputs']),
                matchingMasterRecordFields=len(saved), rig=rig, cameras=saved['cameraErrors'],
                preserved=saved['preservedCameras'], studyCameras=saved['detailCameras'],
                lights=saved['lights'], meshes=saved['fixedMeshes'], fixed=saved['fixedDigest'],
                authoredMeshes=saved['editionMeshes'], authored=saved['authoredDigest'],
                placedTriangles=saved['placedTriangles'], books=saved['books'], unpackedPaths=missing,
                libraries=len(bpy.data.libraries), materials=len(bpy.data.materials),
                fileImageDigests=len(file_images), decoded=decoded, **check_gltf())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--result', type=Path, help='Optional new JSON evidence file outside the restored tree')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    report = inspect()
    bar = ROOT / 'artifacts/phase2b3c'
    if (bar / 'asset-manifest.v1.json').is_file():
        verifier = runpy.run_path(str(ROOT / 'blender/phase2b3c/verify.py'))
        result = verifier['inspect']()
        check(result == phase.read(bar / 'master-check.json'), 'Reopened espresso edition differs from record')
        check(result['geometry'] == phase.read(bar / 'rebuild-check.json')['geometry'],
              'Espresso reconstruction mismatch')
        manifest = phase.read(bar / 'asset-manifest.v1.json')
        check(result['sha256'] == manifest['master']['sha256'], 'Wrong espresso master')
        for entry in manifest['inputs']:
            check(phase.sha(ROOT / entry['file']) == entry['sha256'], 'Changed raster ' + entry['file'])
        report['espresso'] = result
        print('VALIDATED', result['master'], 'packed images', result['decoded'],
              'bar triangles', result['bar']['placedTriangles'], 'mesh signature', result['geometry'])
    if args.result:
        check(not args.result.resolve().is_relative_to(ROOT), 'Write the report outside the restored root')
        with args.result.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=2)
            stream.write('\n')
    print('VALIDATED', report['master'], 'packed images', len(report['decoded']),
          'camera error', max(report['cameras'].values()), 'mesh signature', report['authored'])
