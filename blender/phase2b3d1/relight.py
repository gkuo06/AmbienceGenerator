"""Project each seat's irradiance from its actual dense cloth surface, preserving the shared low UV layout."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import expand as e
import bpy
import numpy as np
import io
from PIL import Image
from irradiance import bake
from surfaces import field
from encode import SOURCE,digest


class Cloth(e.Layout):
    def __init__(self):
        self.grids = []

    def upholstery(self,i,high,low,u,v,flip):
        self.grids.append((high,field(high,flip)[1]))
        return super().upholstery(i,high,low,u,v,flip)


def redraw(seat,chairs,obs,placement,source,path):
    layout = Cloth()
    pieces = list(e.d.chair(seat,layout))
    assert len(pieces)==len(chairs)
    cloth = [p for p in pieces if p.p.shape[1]>30]
    assert len(cloth)==len(layout.grids)==3
    for c,base in zip(pieces,chairs):
        c.light_rect = base.light_rect
    for c,(p,n) in zip(cloth,layout.grids):
        c.p,c.n = p,n
    data,_ = bake(cloth,obs,e.d.args.rays,placement,receiver=None)
    patch = Image.open(io.BytesIO(data))
    target = Image.open(source)
    for c in cloth:
        x,y,w,h = c.light_rect
        rect = (x-3,y-3,x+w+3,y+h+3)
        target.paste(patch.crop(rect),rect)
    target.save(path,compress_level=9)
    print(path,digest(path),flush=True)


out = e.d.args.out
out.mkdir(exist_ok=False,parents=True)
scene=e.d.open_source()
first=e.base(scene)
oat,contents,case,trim,lamp,placement,chairs,volumes,shade=first
fen,M,second,cabinet,rails,groups,record=e.extra(scene,first)
deps=bpy.context.evaluated_depsgraph_get()
def meshes(objects):
    return [o.evaluated_get(deps) if o.modifiers else o for o in objects]
original=[oat,*contents,*case,*trim,*lamp]
redraw(oat,chairs,meshes(original),placement,SOURCE/'indirect.png',out/'indirect.png')
placement['expanded']=True
ext=out.parent/'extension'
redraw(fen,chairs,meshes([fen,*second,*cabinet,*rails,*original]),placement,ext/'fen.png',out/'fen.png')
