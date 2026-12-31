"""Read full-resolution PNGs and quantify the size and locality of the lighting change."""
from pathlib import Path
import json
from PIL import Image, ImageChops, ImageStat

OUT = Path(__file__).resolve().parents[2]/'artifacts/phase2b3d'


def compare():
    summary = {}
    for view,regions in {
        'D':{'chair':[1134,430,1440,754],'bay':[787,165,939,466]},
        'Walk':{'chair':[679,419,1058,799],'bay':[479,16,744,467]},
        'A':{}
    }.items():
        frames = {}
        for key,stem in zip('ABCX',['original/A','study/B','study/C','reference/Cycles']):
            im = Image.open(OUT/f'{stem}-{view}.png')
            assert im.size==(1440,900)
            frames[key] = im.convert('RGB')
        delta = ImageChops.difference(frames['B'],frames['C'])
        summary[view] = dict(changedBoxBC=delta.getbbox(),regions={})
        for name,box in regions.items():
            crops = {key:image.crop(box) for key,image in frames.items()}
            summary[view]['regions'][name] = dict(box=box,
                mean8bitLuma={key:round(ImageStat.Stat(im.convert('L')).mean[0],2) for key,im in crops.items()},
                meanAbsoluteChannelChangeBC=[round(v,2) for v in ImageStat.Stat(delta.crop(box)).mean])
        assert delta.getbbox()
    return summary


if __name__=='__main__':
    with (OUT/'visual-check.json').open('x') as f:
        f.write(json.dumps(compare(),indent=2)+'\n')
