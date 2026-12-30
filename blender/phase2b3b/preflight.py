"""Read-only inspection of 3A. Writes only to the 3B evidence directory."""
import bpy, hashlib, json, sys, zipfile
from pathlib import Path
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]
A = ROOT/'artifacts/phase2b3a'
OUT = ROOT/'artifacts/phase2b3b'
MASTER = ROOT/'blender/authored/phase2b3a/Winter-Cafe-2B3A.blend'
AUTH = ROOT/'blender/authored/phase2b3b'
SRC = ROOT/'blender/source-assets/phase2b3b'
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(p):
    return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def save(p,d):
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def packed():
    return {i.name:hashlib.sha256(i.packed_file.data).hexdigest()
            for i in bpy.data.images if i.source=='FILE' and i.filepath}
def capture(s):
    def matrix(o):
        return [list(r) for r in o.matrix_world]
    return dict(cameras={o.name: [matrix(o),o.data.lens,o.data.sensor_fit,o.data.sensor_height,
                                  o.data.clip_start,o.data.clip_end,o.data.shift_x,o.data.shift_y]
                         for o in s.objects if o.type=='CAMERA' and o.name.startswith('Camera_')},
                lights={o.name:[matrix(o),o.data.type,o.data.energy,list(o.data.color),o.hide_render,
                                 getattr(o.data,'size',None),getattr(o.data,'size_y',None),
                                 getattr(o.data,'shadow_soft_size',None)]
                        for o in s.objects if o.type=='LIGHT'},
                color=[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,
                       s.world.name, list(s.world.node_tree.nodes['Background'].inputs[0].default_value),
                       s.world.node_tree.nodes['Background'].inputs[1].default_value])
def check(s):
    state=capture(s)
    errors={}
    C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
    for p in ('phase2a/cameras.json','phase2b2/original-cameras.json'):
        for v in read(ROOT/'artifacts'/p)['views']:
            k=v['id']
            o=s.objects['Camera_'+k]
            expected=C@Matrix([v['worldMatrix'][i:i+4] for i in range(0,16,4)]).transposed()
            e=max(abs(q-r) for row,other in zip(o.matrix_world,expected) for q,r in zip(row,other))
            assert e<1e-6 and abs(o.data.lens-12*v['projectionMatrix'][5])<1e-5,(k,e)
            errors[k]=max(e,errors.get(k,0))
    assert set(errors)==set('ABCDEF')
    for key,pose in read(A/'final.json')['poses'].items():
        assert state['cameras']['Camera_'+key][0]==pose
    return errors
def inspect():
    OUT.mkdir(exist_ok=True)
    files={}
    def test(path,expected=None):
        digest=sha(path)
        if expected: assert expected==digest,path
        files[path.relative_to(ROOT).as_posix()]=digest
    test(MASTER,read(A/'master-check.json')['sha256'])
    test(MASTER.with_name('recovered-2B2.blend'),read(A/'final.json')['baseSHA256'])
    for p in ('phase2a/cameras.json','phase2b2/original-cameras.json'):
        test(ROOT/'artifacts'/p)
    for r in read(A/'comparison.json').values():
        test(ROOT/r['revised']['file'], r['revised']['sha256'])
    prior=MASTER.with_name('Winter-Cafe-2B3A-handoff.zip')
    count=None
    if prior.exists():
        with zipfile.ZipFile(prior) as f:
            assert f.testzip() is None
            assert hashlib.sha256(f.read(MASTER.relative_to(ROOT).as_posix())).hexdigest()==sha(MASTER)
            count=len(f.namelist())
    sources=read(A/'sources.json')
    for i,p in enumerate(read(A/'prints.json')):
        sources.append(dict(p,file=f'print{i}.jpg'))
    for r in sources:
        path=ROOT/'blender/source-assets/phase2b3a'/r['file']
        if not path.exists():path=ROOT/'.local/recover/blender/authored/phase2b2/sources'/r['file']
        test(path,r['sha256'])
    bpy.ops.wm.open_mainfile(filepath=str(MASTER))
    s=bpy.context.scene
    imgs=packed()
    assert len(imgs)==16 and not bpy.data.libraries
    assert set(imgs.values())==set(r['sha256'] for r in sources)
    data=dict(version='2B.3B.1',inputs=files,packed=imgs,cameraErrors=check(s),handoffMembers=count,
              rig=hashlib.sha256(json.dumps(capture(s),sort_keys=True).encode()).hexdigest())
    if not (OUT/'preflight.json').exists():save(OUT/'preflight.json',data)
    else:
        saved=read(OUT/'preflight.json')
        assert all(saved[k]==data[k] for k in data if k!='handoffMembers')
        if count is not None:assert count==saved['handoffMembers']
    print('Preflight passed',count,len(files),len(imgs),data['cameraErrors'])
    if '--inventory' in sys.argv:
        with (ROOT/'.local/inventory3b.tsv').open('w',encoding='utf8') as f:
            for o in s.objects:
                if o.hide_render or o.type!='MESH':continue
                f.write('\t'.join([o.name,o.users_collection[0].name,o.active_material.name if o.active_material else '-',
                                    *[str(round(n,4)) for n in (*o.matrix_world.translation,*o.dimensions,o.matrix_world.to_euler().z)]])+'\n')
if __name__=='__main__':inspect()
