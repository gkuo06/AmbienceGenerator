"""Run with Blender --background --factory-startup --python-exit-code 1 --python scene.py -- ACTION --root REPO."""
import argparse
import json
import math
import platform
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

COLLECTIONS = ('Architecture', 'Fireplace', 'Furniture', 'Bookshelves', 'Mezzanine', 'Lighting', 'Exterior', 'Decorations')
PROFILES = ((1440, 900), (1920, 1080), (2560, 1080))
# glTF import performs this conversion for geometry. Apply it ONLY to external JSON cameras/points.
THREE_TO_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def matrix_from_column_major(values):
    if len(values) != 16 or not all(math.isfinite(v) for v in values):
        raise ValueError('Expected 16 finite column-major matrix values')
    return Matrix(tuple(tuple(values[col * 4 + row] for col in range(4)) for row in range(4)))


def probe(root):
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.refresh_devices()
    data = {
        'version': bpy.app.version_string, 'buildHash': bpy.app.build_hash.decode(),
        'background': bpy.app.background, 'python': sys.version, 'platform': platform.platform(),
        'executable': bpy.app.binary_path,
        'cyclesDevices': [{'name': d.name, 'type': d.type, 'id': d.id} for d in prefs.devices],
        'referenceEngine': 'BLENDER_EEVEE',
        'notes': ['Device discovery is not a Cycles performance certification. Reference frames use Eevee.',
                  'Factory startup is isolated; no user preferences are saved.'],
    }
    save(root / 'artifacts/phase2b1/blender-installation.json', data)
    print('BLENDER_PROBE', json.dumps(data))


def set_resolution(scene, record):
    scene.render.resolution_x = record['resolution']['width']
    scene.render.resolution_y = record['resolution']['height']
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1


def apply_camera(scene, camera, record):
    # Matrix, not target/yaw/pitch, is the orientation source of truth.
    projection = matrix_from_column_major(record['projectionMatrix'])
    if abs(projection[3][2] + 1) > 1e-7 or abs(projection[3][3]) > 1e-7:
        raise ValueError('Only perspective camera exports are supported')
    width, height = record['resolution']['width'], record['resolution']['height']
    if abs(projection[1][1] / projection[0][0] - width / height) > 1e-6:
        raise ValueError('Projection and drawing-buffer aspect disagree')
    if any(abs(projection[row][col]) > 1e-8 for row, col in ((0, 1), (1, 0), (0, 2), (1, 2))):
        raise ValueError('Shifted/skew projections need explicit support; refusing an approximate match')
    camera.matrix_world = THREE_TO_BLENDER @ matrix_from_column_major(record['worldMatrix'])
    data = camera.data
    data.type = 'PERSP'
    data.sensor_fit = 'VERTICAL'
    data.sensor_height = 24.0
    # P[1,1] = cot(verticalFov / 2), including any Three.js camera zoom.
    data.lens = data.sensor_height * record['projectionMatrix'][5] / 2
    data.shift_x = data.shift_y = 0
    # Use the JSON doubles here; mathutils matrices use float32.
    p = record['projectionMatrix']
    near, far = p[14] / (p[10] - 1), p[14] / (p[10] + 1)
    if abs(near - record['near']) > 1e-6 or abs(far - record['far']) > 1e-5:
        raise ValueError('Clip metadata and projection disagree')
    data.clip_start = near
    data.clip_end = far
    data.dof.use_dof = False
    camera['source_id'] = record['id']
    camera['source_revision'] = record['sceneRevision']
    camera['source_world_matrix'] = record['worldMatrix']
    camera['source_projection_matrix'] = record['projectionMatrix']
    set_resolution(scene, record)
    scene.camera = camera
    bpy.context.view_layer.update()


def import_cameras(root):
    data = read(root / 'blender/generated/cameras.json')
    if data['matrixOrder'] != 'column-major' or data['units'] != 'metres':
        raise ValueError('Unexpected camera convention')
    scene = bpy.context.scene
    collection = bpy.data.collections.get('Cameras')
    if collection is None:
        collection = bpy.data.collections.new('Cameras')
        scene.collection.children.link(collection)
    for record in data['views']:
        name = 'Camera_' + record['id']
        camera = bpy.data.objects.get(name)
        if camera is None:
            camera = bpy.data.objects.new(name, bpy.data.cameras.new(name))
            collection.objects.link(camera)
        apply_camera(scene, camera, record)
    record = next(r for r in data['views'] if r['id'] == 'D')
    apply_camera(scene, bpy.data.objects['Camera_D'], record)


def geometry_report(root):
    manifest = read(root / 'blender/generated/manifest.json')
    errors = []
    max_bounds = max_transform = 0.0
    counts = {name: 0 for name in COLLECTIONS}
    triangles = 0
    for original in manifest['objects']:
        obj = bpy.data.objects.get(original['name'])
        if obj is None or obj.type != 'MESH':
            errors.append('Missing mesh: ' + original['name'])
            continue
        counts[original['collection']] += 1
        expected_matrix = THREE_TO_BLENDER @ matrix_from_column_major(original['matrix']) @ THREE_TO_BLENDER.inverted()
        matrix_error = max(abs(obj.matrix_world[r][c] - expected_matrix[r][c]) for r in range(4) for c in range(4))
        max_transform = max(max_transform, matrix_error)
        corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
        actual = [[min(p[i] for p in corners) for i in range(3)], [max(p[i] for p in corners) for i in range(3)]]
        lo, hi = original['bounds']
        expected = [[lo[0], -hi[2], lo[1]], [hi[0], -lo[2], hi[1]]]
        bound_error = max(abs(actual[e][i] - expected[e][i]) for e in range(2) for i in range(3))
        max_bounds = max(max_bounds, bound_error)
        if matrix_error > 0.0002 or bound_error > 0.0002:
            errors.append({'object': obj.name, 'transformError': matrix_error, 'boundsErrorMetres': bound_error})
        triangles += sum(len(poly.vertices) - 2 for poly in obj.data.polygons)
        if obj.get('sourceCollection') != original['collection'] or original['collection'] not in [c.name for c in obj.users_collection]:
            errors.append('Collection mismatch: ' + obj.name)
    expected_names = {o['name'] for o in manifest['objects']}
    unexpected = [o.name for o in bpy.context.scene.objects if o.type == 'MESH' and o.name not in expected_names]
    if unexpected:
        errors.append({'unexpectedMeshes': unexpected})
    expected_triangles = sum(o['triangles'] for o in manifest['objects'])
    if triangles != expected_triangles:
        errors.append({'expectedTriangles': expected_triangles, 'actualTriangles': triangles})
    report = {'revision': manifest['revision'], 'meshes': len(manifest['objects']), 'collections': counts,
              'triangles': triangles, 'maxTransformElementError': max_transform, 'maxBoundsErrorMetres': max_bounds,
              'toleranceMetres': 0.0002, 'collidersExcluded': manifest['colliderCountNotExported'], 'errors': errors, 'passed': not errors}
    save(root / 'artifacts/phase2b1/geometry.json', report)
    if errors:
        raise RuntimeError('Geometry alignment failed: ' + json.dumps(errors[:5]))
    return report


def build(root):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Three.js uses relative scene radiance. Blender's unitless COMPAT mode keeps
    # sun strength I and converts point intensity I to 4*pi*I power, without tuning.
    bpy.ops.import_scene.gltf(filepath=str(root / 'blender/generated/cafe.glb'),
                              export_import_convert_lighting_mode='COMPAT', import_shading='NORMALS')
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    collections = {}
    for name in COLLECTIONS:
        collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)
        collections[name] = collection
    for obj in list(scene.objects):
        name = obj.get('sourceCollection', 'Lighting' if obj.type == 'LIGHT' else 'Decorations')
        collection = collections[name]
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)
        if obj.type == 'LIGHT':
            obj.data.use_shadow = bool(obj.get('sourceCastShadow', False))
    for collection in list(bpy.data.collections):
        if collection.name not in COLLECTIONS and not collection.objects and not collection.children:
            bpy.data.collections.remove(collection)
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.film_transparent = False
    # Inspect the transferred light rig without adding artistic lights or exposure compensation.
    scene.world = bpy.data.worlds.new('Untransferred environment (black)')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    scene['source_revision'] = read(root / 'blender/generated/manifest.json')['revision']
    scene['coordinate_conversion'] = 'glTF importer converts geometry once; external cameras use C @ worldMatrix once'
    scene['purpose'] = 'Phase 2B.1 geometry and camera interoperability; no art pass'
    import_cameras(root)
    verify(root)
    apply_camera(scene, bpy.data.objects['Camera_D'], camera_record(root, 1440, 900))
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(root / 'blender/generated/winter-cafe-master.blend'))


def camera_record(root, width, height):
    data = read(root / f'blender/generated/cameras-{width}x{height}.json')
    return next(r for r in data['views'] if r['id'] == 'D')


def verify(root):
    geometry = geometry_report(root)
    manifest = read(root / 'blender/generated/manifest.json')
    scene = bpy.context.scene
    camera = bpy.data.objects['Camera_D']
    profiles = []
    failures = []
    for width, height in PROFILES:
        record = camera_record(root, width, height)
        if record['sceneRevision'] != scene['source_revision'] or manifest['revision'] != scene['source_revision']:
            raise RuntimeError('Stale Blender master or camera export: scene revisions disagree')
        apply_camera(scene, camera, record)
        source = read(root / f'artifacts/phase2b1/three-landmarks-{width}x{height}.json')
        points = []
        for binding in manifest['landmarks']:
            obj = bpy.data.objects[binding['object']]
            # Project the actual imported landmark object, not a second copy of the input coordinate.
            point = obj.matrix_world @ (THREE_TO_BLENDER @ Vector(binding['local']))
            normalized = world_to_camera_view(scene, camera, point)
            pixel = [normalized.x * width, (1 - normalized.y) * height]
            three = next(p['pixel'] for p in source if p['name'] == binding['name'])
            discrepancy = math.dist(pixel, three)
            rounded_error = math.dist(pixel, binding['referencePixel']) if (width, height) == (1440, 900) else None
            in_frame = 0 <= normalized.x <= 1 and 0 <= normalized.y <= 1 and normalized.z > 0
            points.append({'name': binding['name'], 'object': obj.name, 'threePixel': three, 'blenderPixel': pixel,
                           'errorPixels': discrepancy, 'givenReferencePixel': binding['referencePixel'] if rounded_error is not None else None,
                           'givenReferenceErrorPixels': rounded_error, 'inFrame': in_frame})
            if discrepancy > 2 or (rounded_error is not None and rounded_error > 2) or not in_frame:
                failures.append(f'{width}x{height}: {binding["name"]}')
        # Compare Blender's evaluated projection independently of the point projection helper.
        evaluated = camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=width, y=height, scale_x=1, scale_y=1)
        expected = matrix_from_column_major(record['projectionMatrix'])
        projection_error = max(abs(evaluated[r][c] - expected[r][c]) for r in range(4) for c in range(4))
        if projection_error > 1e-5:
            failures.append(f'{width}x{height}: projection matrix mismatch')
        profiles.append({'width': width, 'height': height, 'sensorFit': camera.data.sensor_fit,
                         'sensorHeightMm': camera.data.sensor_height, 'focalLengthMm': camera.data.lens,
                         'verticalFovDegrees': math.degrees(2 * math.atan(12 / camera.data.lens)),
                         'near': camera.data.clip_start, 'far': camera.data.clip_end,
                         'projectionMatrixMaxError': projection_error, 'landmarks': points})
    result = {'revision': manifest['revision'], 'origin': 'upper-left, continuous pixel coordinates', 'tolerancePixels': 2,
              'profiles': profiles, 'geometryPassed': geometry['passed'], 'failures': failures, 'passed': not failures}
    save(root / 'artifacts/phase2b1/alignment.json', result)
    print('ALIGNMENT_RESULT', json.dumps(result))
    if failures:
        raise RuntimeError('Camera alignment failed: ' + ', '.join(failures))


def render(root):
    scene = bpy.context.scene
    if scene['source_revision'] != read(root / 'blender/generated/manifest.json')['revision']:
        raise RuntimeError('Rebuild the master: export revision changed')
    for width, height in PROFILES:
        apply_camera(scene, bpy.data.objects['Camera_D'], camera_record(root, width, height))
        scene.render.filepath = str(root / f'artifacts/phase2b1/blender-D-{width}x{height}.png')
        bpy.ops.render.render(write_still=True)
    save(root / 'artifacts/phase2b1/render-settings.json', {
        'blenderVersion': bpy.app.version_string, 'engine': scene.render.engine,
        'viewTransform': scene.view_settings.view_transform, 'look': scene.view_settings.look,
        'exposure': scene.view_settings.exposure, 'profiles': PROFILES,
        'lighting': 'Original punctual lights, glTF COMPAT convention (sun=I, point=4*pi*I); source shadow flags. No added lights. Unsupported ambient environment omitted.',
    })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('probe', 'build', 'cameras', 'render', 'verify'))
    parser.add_argument('--root', type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    root = args.root.resolve()
    if args.action == 'probe':
        probe(root)
    elif args.action == 'build':
        build(root)
    else:
        bpy.ops.wm.open_mainfile(filepath=str(root / 'blender/generated/winter-cafe-master.blend'))
        if args.action == 'cameras':
            import_cameras(root)
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.wm.save_as_mainfile(filepath=str(root / 'blender/generated/winter-cafe-master.blend'))
        elif args.action == 'render':
            render(root)
        else:
            verify(root)


if __name__ == '__main__':
    main()
