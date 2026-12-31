"""Create or reopen the small, packed low-poly working edition, without opening the source."""
import sys
from pathlib import Path
import json

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import EDITIONS, ROOT, sha, inspect

import argparse
parser = argparse.ArgumentParser()
parser.add_argument('action',choices=['create','check'])
parser.add_argument('--edition',choices=['v1','v2'],default='v2')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
EDITION = EDITIONS/args.edition
NAME = f'blender/authored/phase2b3d/Hearth-study-{args.edition}.blend'
DEST = ROOT/NAME
EVIDENCE = ROOT/'artifacts/phase2b3d'
RECORD = (EVIDENCE if args.edition=='v1' else EVIDENCE/args.edition)/'working-edition.json'


def create():
    if DEST.exists() or RECORD.exists():
        raise FileExistsError('Keep the existing edition. Choose a new version for new work.')
    inspect(EDITION,True,args.edition)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(EDITION/'salon.glb'),merge_vertices=False)
    scene = bpy.context.scene
    scene.name = 'L’hiver | Hearth study '+args.edition
    scene.unit_settings.system = 'METRIC'
    scene['source'] = RECORD.relative_to(ROOT).as_posix()
    scene['lightmap'] = 'UV 1. Linear RGB * 2 replaces hemisphere irradiance. Alpha masks diffuse IBL.'
    scene['contact'] = 'Rug receiver in Three.js. Separate from material albedo.'
    for image in list(bpy.data.images):
        if image.users and image.source=='FILE':
            if not image.packed_file:
                image.pack()
    for filename in ('indirect.png','contact.png'):
        preview = bpy.data.images.load(str(EDITION/filename))
        preview.colorspace_settings.name = 'Non-Color'
        preview.use_fake_user = True
        preview.pack()
        preview.filepath = '//'+filename
    # Deliberately leave the lighting study disconnected. It needs Three's separate live lights.
    for ob in scene.objects:
        if ob.type=='MESH':
            ob['lighting_uv'] = ob.data.uv_layers[1].name
            ob['units'] = 'metres'
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.filepaths
    prefs.save_version = 0
    live = {im.name:im for im in bpy.data.images if im.source=='FILE' and im.users}
    assert len(live)>=6 and all(im.packed_file for im in live.values()),list(live)
    assert sorted(ob.name for ob in scene.objects)==['Fauteuil','Rayon']
    DEST.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,relative_remap=False)


def verify():
    bpy.ops.wm.open_mainfile(filepath=str(DEST),load_ui=False)
    scene = bpy.context.scene
    inventory = json.loads((EDITION/'inventory.json').read_text())
    meshes = {}
    for ob in scene.objects:
        assert ob.type=='MESH',ob.name
        me = ob.data
        me.calc_loop_triangles()
        meshes[ob.name] = dict(triangles=len(me.loop_triangles),uvs=len(me.uv_layers),
                               material=ob.active_material.name)
        assert len(me.uv_layers)==2
        assert len(me.loop_triangles)==inventory['meshes'][ob.name]['triangles']
    assert sorted(meshes)==['Fauteuil','Rayon']
    images = {}
    for im in bpy.data.images:
        if im.source!='FILE' or not im.users:
            continue
        assert im.packed_file and min(im.size)>0,im.name
        images[im.name] = list(im.size)
    assert len(images)>=6 and not bpy.data.libraries,images
    return dict(path=NAME,bytes=DEST.stat().st_size,sha256=sha(DEST),meshes=meshes,images=images,
                runtime=sha(EDITION/'salon.glb'),approvedSource=inventory['master'])


if __name__=='__main__':
    action = args.action
    if action=='create':
        create()
        result = verify()
        RECORD.parent.mkdir(parents=True,exist_ok=True)
        with RECORD.open('x',encoding='utf8') as f:
            json.dump(result,f,indent=2)
            f.write('\n')
    elif action=='check':
        result = verify()
        assert result==json.loads(RECORD.read_text(encoding='utf8'))
    else:
        raise SystemExit('Use create or check')
    print(result)
