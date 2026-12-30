import sys
import argparse
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from common import AUTHORED, EVIDENCE, MASTER, set_camera, cycles, save_json

parser=argparse.ArgumentParser()
parser.add_argument('--view',choices=['D','A','Detail'],default='D')
parser.add_argument('--width',type=int,default=1440)
parser.add_argument('--height',type=int,default=900)
parser.add_argument('--samples',type=int,default=64)
parser.add_argument('--scale',type=int,default=100)
parser.add_argument('--final',action='store_true')
parser.add_argument('--name',default='cycles-D-preview-v1')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
scene=bpy.context.scene
device=cycles(scene,args.samples)
if args.final:scene.cycles.adaptive_threshold=.006
if args.view=='Detail':
    scene.camera=bpy.data.objects['Camera_Detail']
    scene.render.resolution_x=args.width;scene.render.resolution_y=args.height
else:set_camera(scene,args.view,args.width,args.height)
scene.render.resolution_percentage=args.scale
path=EVIDENCE/(args.name+'.png')
scene.render.filepath=str(path)
start=time.perf_counter()
bpy.ops.render.render(write_still=True)
save_json(EVIDENCE/(args.name+'.json'),{
    'view':args.view,'width':round(args.width*args.scale/100),'height':round(args.height*args.scale/100),
    'samples':args.samples,'adaptiveThreshold':scene.cycles.adaptive_threshold,
    'denoising':scene.cycles.use_denoising,'device':device,'engine':'CYCLES',
    'seconds':time.perf_counter()-start,'viewTransform':scene.view_settings.view_transform,
    'look':scene.view_settings.look,'exposure':scene.view_settings.exposure,
    'source':str(MASTER),'image':str(path),
})
print('CYCLES_REFERENCE',str(path))
