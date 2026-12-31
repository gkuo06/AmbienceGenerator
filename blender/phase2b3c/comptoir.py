"""Build, study, and render the 3C edition. All saves are new files."""
import sys,os,time,json,bpy
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'phase2b3b')]
from preflight import ROOT,sha,read,check,capture,OUT as PRIOR,AUTH as BASE
from mathutils import Vector
import atelier as a, joinery, machine
from studio import devices

OLD=BASE/'Winter-Cafe-2B3B.blend'
OUT=ROOT/'artifacts/phase2b3c'
MASTER=ROOT/'blender/authored/phase2b3c/Winter-Cafe-2B3C.blend'
SHOTS={'A':(1920,1080),'C':(1600,1000),'F':(1600,1000),'Machine':(1620,1080),
       'Pastry':(1620,1080),'Station':(1920,1080),'Stool':(1600,1000)}

def write(path,obj):
    with path.open('x',encoding='utf8') as f:
        json.dump(obj,f,indent=2,ensure_ascii=False)
        f.write('\n')

def studies():
    for name,p,t,f in [
        ('Machine',(-5.516,.093,1.60),(-6.415,.561,1.349),27.8),
        ('Pastry',(-3.69,-.008,1.62),(-5.014,.61,1.355),36),
        ('Station',(-4.64,-.15,2.212),(-6.45,-.302,1.446),15.4),
        ('Stool',(-4.08,-.89,1.555),(-6.395,.387,1.397),30)]:
        data=bpy.data.cameras.new('3C / '+name)
        data.lens=f
        data.clip_start=.012
        T=a.at(*p)@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
        a.place(name,data,T,a.STUDY)

def render(s,dest,views,final,info):
    api,devices_used=devices(s)
    print('Device',api,devices_used,flush=True)
    s.render.engine='CYCLES'
    s.render.use_persistent_data=True
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_min_samples=6
    s.cycles.use_denoising=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_depth='16' if final else '8'
    info.update(backend=api,devices=devices_used,views={})
    for k in views:
        x,y=SHOTS[k]
        if not final:x,y=x//2,y//2
        file=dest/(f'cycles-{k}-{x}x{y}.png' if final else f'{k}.png')
        if file.exists():raise FileExistsError(file)
        s.camera=s.objects['Camera_'+k if len(k)==1 else '3C / '+k]
        s.render.resolution_x=x;s.render.resolution_y=y
        s.render.resolution_percentage=100
        s.cycles.samples=(48 if k in ('Machine','Pastry') else 32) if final else 10
        s.cycles.adaptive_threshold=(.026 if final else .062)
        s.render.filepath=str(file)
        t=time.time()
        bpy.ops.render.render(write_still=True)
        view=dict(filename=file.name,seconds=round(time.time()-t,2),resolution=[x,y],sha256=sha(file),
                  samples=s.cycles.samples,threshold=s.cycles.adaptive_threshold)
        info['views'][k]=view
        print(k,view,flush=True)
    write(dest/('final.json' if final else 'review.json'),info)

def main():
    mode,directory,*views=sys.argv[sys.argv.index('--')+1:]
    if mode not in ['study','build','render']:raise ValueError(mode)
    dest=Path(directory).resolve()
    if not (dest.is_relative_to(OUT) or not dest.is_relative_to(ROOT)):raise ValueError(dest)
    dest.mkdir(exist_ok=True,parents=True)
    edition=MASTER if dest==OUT else dest/MASTER.name
    if mode=='build' and edition.exists():raise FileExistsError(edition)
    assert sha(OLD)==read(PRIOR/'master-check.json')['sha256']
    scene=edition if mode=='render' else OLD
    if mode=='render':assert sha(scene)==read(dest/'build.json')['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False)
    s=bpy.context.scene
    info=dict(phase='2B.3C.1',source=sha(scene),blender=bpy.app.version_string,cameraErrors=check(s))
    if mode!='render':
        original=capture(s)
        info['hidden']=joinery.retire(s)
        pinned=OUT/'asset-manifest.v1.json'
        if pinned.exists():
            records=read(pinned)['inputs']
            assert {r['file']:r['sha256'] for r in records}=={p.relative_to(ROOT).as_posix():sha(p) for p in a.SOURCE.glob('*.png')}
        a.init()
        joinery.millwork()
        machine.machine()
        import servicebar
        servicebar.tools()
        servicebar.fitout()
        import patisserie
        patisserie.vitrine()
        studies()
        bpy.context.view_layer.update()
        current=capture(s)
        current['lights']={k:v for k,v in current['lights'].items() if k in original['lights']}
        assert original==current
        info['groups']={k:len(v.objects) for k,v in a.groups.items()}
        print('Bar',info['groups'],flush=True)
    if mode=='build':
        s.camera=s.objects['Camera_A']
        s.render.resolution_x=1920;s.render.resolution_y=1080
        s.render.resolution_percentage=100
        s.render.filepath='//entrance-3C.png'
        s.render.use_persistent_data=False
        s.cycles.samples=32
        s.cycles.adaptive_threshold=.026
        edition.parent.mkdir(parents=True,exist_ok=True)
        assert not edition.exists()
        bpy.ops.wm.save_as_mainfile(filepath=str(edition),compress=True)
        info.update(master=edition.name,sha256=sha(edition),bytes=edition.stat().st_size)
        write(dest/'build.json',info)
    else:
        render(s,dest,views or SHOTS.keys(),mode=='render',info)

if __name__=='__main__':main()
