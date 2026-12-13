"""Fetch the listed CC0 textures from the Poly Haven file manifest and verify checksums."""
from pathlib import Path
import hashlib
import json
import subprocess

originals={
    'granite':('granite_wall',('Diffuse',)),
    'path':('concrete_pavers',('Diffuse',)),
    'grass':('grass_ground',('Diffuse',)),
    'tile':('concrete_tile_facade',('Diffuse',)),
    'asphalt':('asphalt_02',('Diffuse',)),
    'bark':('bark_brown_01',('Diffuse',)),
    'ashlar':('stone_tile_wall',('Diffuse','nor_gl','arm')),
    'wall':('granite_wall',('nor_gl',)),
    'pavers':('concrete_pavers',('nor_gl','arm')),
    'road':('asphalt_02',('nor_gl','arm')),
    'lawn':('grass_ground',('nor_gl',)),
    'brick':('red_brick_03',('Diffuse','nor_gl')),
    'walkway':('concrete_pavement',('Diffuse','nor_gl')),
    'slab':('brushed_concrete',('Diffuse',)),
    'polished':('granite_tile',('Diffuse','nor_gl')),
}
def fetch(url):
    return subprocess.check_output(['curl','-A','DonggukWalk AssetBuild/1.0','-fsSL','--retry','2','--max-time','40',url])
dest=Path(__file__).with_name('materials')
dest.mkdir(exist_ok=True)
manifest={}
for alias,(key,kinds) in originals.items():
    if key not in manifest:
        manifest[key]=json.loads(fetch('https://api.polyhaven.com/files/'+key))
    info=manifest[key]
    for kind in kinds:
        entry=info.get(kind,{}).get('1k',{}).get('jpg')
        if not entry:
            raise RuntimeError('Missing 1K JPG '+key+' '+kind)
        name=alias+{'Diffuse':'','nor_gl':'_n','arm':'_arm'}[kind]+'.jpg'
        f=dest/name
        if not entry['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/'):
            raise RuntimeError('Unexpected file URL')
        data=f.read_bytes() if f.is_file() else fetch(entry['url'])
        if hashlib.md5(data).hexdigest()!=entry['md5']:
            raise RuntimeError('Checksum mismatch for '+key)
        if not f.is_file():
            f.write_bytes(data)
        print(name,len(data),flush=True)

sky=dest/'sky.hdr'
url='https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/kloofendal_48d_partly_cloudy_puresky_2k.hdr'
data=sky.read_bytes() if sky.is_file() else fetch(url)
if hashlib.md5(data).hexdigest()!='2eba3a4d7eeb23cbfbeca364c97e7980':
    raise RuntimeError('Checksum mismatch for sky')
if not sky.is_file():
    sky.write_bytes(data)
