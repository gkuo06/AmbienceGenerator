"""Compare identical camera captures at native scale. Keep image differences distinct from quality judgments."""
from pathlib import Path
import json
import sys
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'artifacts/phase2b3d1'
CROPS = {'Detail':(365,346,695,594),'Cloth':(540,333,870,581),'Shelf':(677,183,1007,431),
         'Foot':(564,334,894,582),'Fen':(517,347,847,595),'Bay':(412,170,742,418)}


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def diff(a,b):
    s = ImageStat.Stat(ImageChops.difference(a,b))
    return {'mae':round(sum(s.mean)/3,4),'rmse':round((sum(x*x for x in s.rms)/3)**.5,4),
            'peak':max(t[1] for t in s.extrema)}


def compare(groups,out):
    out.mkdir(exist_ok=False,parents=True)
    cameras,metrics,images = {},{},{}
    for name,folder,key in groups:
        record = read(folder/(key+'-capture.json'))
        images[name] = {}
        info = record['info']
        row = dict(assets=info['assetBytes'],codec=info['hearth'].get('loading',{}).get('codec'),
                   memory=info.get('inventory',{}).get('bytes'),views={})
        for view,item in record['views'].items():
            pose = [item['camera'][k] for k in ('worldMatrix','projectionMatrix')]
            assert cameras.setdefault(view,pose)==pose,(name,view)
            with Image.open(folder/(key+'-'+view+'.png')) as im:
                im = im.convert('RGB')
                assert im.size==(1440,900)
                images[name][view] = im
                ref = images[groups[0][0]][view]
                values = diff(ref,im)
                if view in CROPS:
                    values['crop'] = diff(ref.crop(CROPS[view]),im.crop(CROPS[view]))
                row['views'][view] = values
        metrics[name] = row
    for view,rect in CROPS.items():
        w,h = 330,248
        sheet=Image.new('RGB',(w*len(groups),h))
        for i,name in enumerate(images):
            sheet.paste(images[name][view].crop(rect),(w*i,0))
        sheet.save(out/(view+'.png'))
    (out/'metrics.json').write_text(json.dumps(dict(crops=CROPS,samples=metrics),indent=2)+'\n')


if __name__=='__main__':
    if len(sys.argv)>1:
        compare([('UASTC',BASE/'visual','D')]+[(v,Path(sys.argv[1]),v) for v in 'TRLUW'],BASE/'options')
    else:
        compare([('Corrected',BASE/'baseline','C'),('Optimized',BASE/'final','D'),('Expanded',BASE/'final','E')],
                BASE/'compare')
