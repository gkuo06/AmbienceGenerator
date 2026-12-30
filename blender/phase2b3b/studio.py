"""Build from a verified packed 3A master. Never save over an existing edition."""
import sys,time,hashlib,json,os
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from preflight import *
from mathutils import Vector
import workshop as w, furniture

def retire(phase):
    retired=[]
    for col in bpy.data.collections:
        for o in col.objects:
            if o.type!='MESH' or o.hide_render:continue
            x,y,z=o.location
            stem=o.name.split('.')[0]
            m=o.active_material.name if o.active_material else ''
            hide=False
            if col.name=='Furniture':
                bar=(x<-4.42 and -3.32<y<2.7)
                lamp=(m in ('Satin brass','MeshStandardMaterial_038','MeshBasicMaterial_039')
                      and ((y>5.7 and z>4.10) or (x<-4.9 and y<-4 and z>.8)))
                hide=not bar and not lamp and m!='MeshStandardMaterial_025'
                if phase>=2 and bar and x>-5.65 and z>1.15:hide=True
            if col.name=='Bookshelves' and phase>=2 and m!='Fumed walnut':hide=True
            if col.name=='Decorations' and phase>=2 and m in ('Fumed walnut','Moss velvet','MeshStandardMaterial_018'):hide=True
            if phase>=2:
                if col.name.endswith('Botanical accents'):hide=True
                if col.name.endswith('Porcelain and bindings') and stem!='Coal spark':hide=True
                if stem in ('Crema','Espresso','Bubble','Deckle edges','Tooling','Book board'):hide=True
            if hide:
                retired.append(o.name)
    for key in retired:
        o=bpy.data.objects[key]
        o.hide_render=True
        o.hide_viewport=True
    return retired

def devices(s):
    prefs=bpy.context.preferences.addons['cycles'].preferences
    s.cycles.device='CPU'
    for backend in (os.getenv('CAFE_DEVICE','OPTIX'),'CUDA','HIP','METAL','ONEAPI'):
        if backend=='CPU':break
        try:
            prefs.compute_device_type=backend
            prefs.refresh_devices()
        except (TypeError,RuntimeError):continue
        for d in prefs.devices:d.use=d.type==backend
        if any(d.use for d in prefs.devices):
            s.cycles.device='GPU'
            return backend,[d.name for d in prefs.devices if d.use]
    return 'CPU',[]
def detail_camera(key,eye,target,lens):
    data=bpy.data.cameras.new('Study '+key)
    data.lens=lens
    data.clip_start=.014
    obj=w.place('Study '+key,data,w.at(*eye),'08  Inspection cameras')
    obj.matrix_world=w.at(*eye) @ (Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_matrix().to_4x4()
def build(s,phase):
    old=capture(s)
    t=time.time()
    retired=retire(phase)
    w.init()
    rug=s.objects['Furniture_04788']
    assert not rug.hide_render
    # Retain the fitted rug, including its supporting surface 28 mm above the floor.
    rug.data=rug.data.copy()
    rug.active_material=w.mat('Kilim / madder and indigo',(.27,.165,.074),.82)
    n,link,b=w.tree(rug.active_material)
    tuft=w.photo(rug.active_material,'merino.jpg',(-628,135))
    tex=w.node(n,'TexCoord',-935,161)
    link(tex.outputs['Generated'],tuft.inputs[0])
    link(tuft.outputs[0],b.inputs[0])
    b.inputs['Sheen Weight'].default_value=.12
    noise=w.node(n,'TexNoise',-690,-370)
    noise.inputs['Scale'].default_value=1171
    bump=w.node(n,'Bump',-310,-320)
    bump.inputs['Strength'].default_value=.27
    bump.inputs['Distance'].default_value=.002
    link(noise.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],b.inputs['Normal'])
    furniture.build()
    print('Joinery',time.time()-t,flush=True)
    if phase>=2:
        import library,flora,service
        flora.init()
        library.build()
        print('Stacks',time.time()-t,flush=True)
        flora.build()
        service.build()
        print('Tables',time.time()-t,flush=True)
    detail_camera('Lounge',(.18,4.85,1.365),(1.73,3.45,.55),42)
    detail_camera('Library',(.95,3.31,1.94),(2.87,5.60,1.89),49)
    detail_camera('Cafe',(-.095,-4.26,1.72),(-1.48,-2.81,.65),44)
    detail_camera('Reading',(-.74,3.30,1.49),(-.01,4.16,.619),54)
    detail_camera('Bentwood',(-.03,-.11,1.15),(-1.165,-2.1,.46),42)
    detail_camera('Folio',(1.952,4.25,2.398),(2.59,5.63,2.49),64)
    bpy.context.view_layer.update()
    assert capture(s)==old,'Lighting or camera drift'
    return dict(retired=len(retired),elapsed=time.time()-t,groups={k:len(c.objects) for k,c in w.groups.items()})

def render(s,stage,views,final,info,dest):
    opt,gpus=devices(s)
    print('Rendering',stage,opt,gpus,flush=True)
    s.render.use_persistent_data=True
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_depth='16' if final else '8'
    info.update(blender=bpy.app.version_string,backend=opt,devices=gpus,views={})
    for k in views:
        ref=k in ('A','D')
        x,y={'A':(1920,1080),'D':(1440,900),'C':(1600,1000)}.get(k,(1440,1080))
        if not final:
            x,y=x//2,y//2
        s.camera=s.objects['Camera_'+k if len(k)==1 else 'Study '+k]
        s.render.resolution_x=x;s.render.resolution_y=y
        s.render.resolution_percentage=100
        s.cycles.samples=(256 if ref else 160) if final else (10 if stage=='1' else 16)
        s.cycles.adaptive_threshold=(.008 if ref else .013) if final else .065
        name=f'cycles-{k}-{x}x{y}' if final else f'v{stage}-{k}'
        p=dest/(name+'.png')
        s.render.filepath=str(p)
        t=time.time()
        bpy.ops.render.render(write_still=True)
        info['views'][k]=dict(file=p.name,seconds=round(time.time()-t,3),samples=s.cycles.samples,
                              threshold=s.cycles.adaptive_threshold,resolution=[x,y],sha256=sha(p))
        save(dest/('final.json' if final else f'v{stage}.json'),info)
        print('Saved',k,info['views'][k],flush=True)
def main():
    args=sys.argv[sys.argv.index('--')+1:]
    stage=args[0]
    if stage not in ('preview','final','render'):raise ValueError('Choose preview, final or render')
    final=stage=='final'
    tag=os.getenv('CAFE_3B_COPY','')
    if tag and not tag.isalnum():raise ValueError('Use an alphanumeric copy name')
    dest=AUTH/tag if tag else OUT
    edition=AUTH/tag/'Winter-Cafe-2B3B.blend'
    if final and edition.exists():raise FileExistsError('Preserve this named edition. Use render to reuse it.')
    manifest=read(OUT/'asset-manifest.v1.json')
    for p,h in manifest['base'].items():
        if p.endswith(MASTER.name) or 'cameras.json' in p:assert sha(ROOT/p)==h,p
    if stage!='render':
        for r in manifest['inputs']:assert sha(ROOT/r['file'])==r['sha256'],r['file']
    bpy.ops.wm.open_mainfile(filepath=str(edition if stage=='render' else MASTER))
    s=bpy.context.scene
    data={'stage':stage,'sourceSHA256':sha(MASTER),'cameraErrors':check(s)}
    if stage!='render':
        data.update(build(s,9))
    if final:
        edition.parent.mkdir(exist_ok=True,parents=True)
        s.camera=s.objects['Camera_A']
        s.render.resolution_x=1920;s.render.resolution_y=1080
        s.render.filepath='//entrance-3B.png'
        s.cycles.samples=256;s.cycles.adaptive_threshold=.008
        s.render.use_persistent_data=False
        bpy.ops.file.pack_all()
        data['images']=len(packed())
        bpy.ops.wm.save_as_mainfile(filepath=str(edition),compress=True)
        data['editionSHA256']=sha(edition)
        save(dest/'build.json',data)
    if stage=='render':
        final=True
        data=read(dest/'build.json')
    views=args[1:] or ['A','D','C','Lounge','Library','Bentwood','Folio','Reading','Cafe']
    if stage!='final':dest=edition.parent/stage
    dest.mkdir(exist_ok=True,parents=True)
    if views!=['none']:render(s,stage,views,final,data,dest)
if __name__=='__main__':main()
