"""Read only. Run in factory Blender with --disable-autoexec, as for edition.py."""
import bpy,hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
catalog=json.loads((ROOT/'scripts/handoff/approved.json').read_bytes())['assets']
working='blender/authored/phase2b3g1/r2/West-Counter-G1-r2.blend'
source='blender/authored/phase2b3c/Winter-Cafe-2B3C.blend'
record='blender/authored/phase2b3g1/r2/selection.json'
for path in ['blender/authored/phase2b3g1/West-Counter-G1.blend','blender/authored/phase2b3g1/selection.json']:
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==catalog[path]
current=ROOT/'public/assets/west/v1'
def check(path,expected):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError(path)
for key in [source,working,record]:check(ROOT/key,catalog[key])
selection=json.loads((ROOT/record).read_bytes())
manifest=json.loads((current/'edition.json').read_bytes())
assert manifest['files']['beurre.glb']['sha256']==selection['beurre']
assert selection['sha256']==catalog[working] and selection['source']==catalog[source]
for name,entry in manifest['files'].items():check(current/name,entry['sha256'])
for name,sha in manifest['inputs'].items():check(ROOT/'blender/source-assets'/name,sha)
def inventory(name):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/name),load_ui=False)
    def matrices():
        return {o.name:[v for row in o.matrix_world for v in row]
                for o in bpy.context.scene.objects if o.type=='CAMERA' or o.name in selection['selection']}
    return matrices(),{im.name:hashlib.sha256(im.packed_file.data).hexdigest()
                       for im in bpy.data.images if im.packed_file}
transforms,images=inventory(source)
new,packed=inventory(working)
assert packed==images and len(images)==56
assert transforms==new
g=bpy.data.objects['Beurre'].data
g.calc_loop_triangles()
assert len(g.loop_triangles)==selection['triangles']==994 and len(g.uv_layers)
assert sum(o.data==g and o.name.startswith('3C / Croissant au beurre') for o in bpy.data.objects)==7
doors=[o for o in bpy.data.objects if o.name.startswith('3C / Fielded door') and o.location.x>-5.4]
assert len(doors)==selection['doors'] and all(o.data.materials[0].name=='Oiled walnut' for o in doors)
for key in [working,source,record]:check(ROOT/key,catalog[key])
print(json.dumps(dict(match=True,matchedMatrices=len(transforms),images=len(packed),changedDoors=len(doors),
                      linkedScans=7,sourceInputs=len(manifest['inputs']),runtimeFiles=len(manifest['files']))))
