"""Create the route subset for Dongguk Walk. Usage: python3 extension.py dongguk.osm paths.tsv"""
from xml.etree import ElementTree as ET
from pathlib import Path
from pyproj import Transformer
import sys

selected = ('268231333','268231941','270031929','270032326','1346181912',
            '270031932','272227727','272227728','272259352','272259353','272259519','272259520','272259521',
            '268231221','270032444',
            '268230579','270032530','270032386','270032663','272258960',
            '268230312','268230313','268230578','272227616','272228599','272228598',
            '783740004','270032385','272227564')
doc = ET.parse(sys.argv[1])
mapper = Transformer.from_crs(4326,5174,always_xy=True,allow_ballpark=False)
nodes = {n.get('id'): mapper.transform(float(n.get('lon')),float(n.get('lat'))) for n in doc.findall('node')}

def local(key):
    e,n = nodes[key]
    x,z = e-199946.438,450661.611-n
    return (.9429*x+.33308*z,-.33308*x+.9429*z)

ways = {w.get('id'): w for w in doc.findall('way')}
with Path(sys.argv[2]).open('w',encoding='utf-8') as f:
    print('# Map data © OpenStreetMap contributors | https://www.openstreetmap.org/copyright | https://opendatacommons.org/licenses/odbl/1-0/',file=f)
    print('# Dongguk Walk local metres. X and Z rotated from EPSG:5174, see research/extension.py. No measured deck heights.',file=f)
    print('# id\tkind\tname\tupdated\tX Z ...',file=f)
    for i in selected:
        w = ways[i]
        tags={t.get('k'):t.get('v') for t in w.findall('tag')}
        pts=[local(n.get('ref')) for n in w.findall('nd')]
        if pts[0]==pts[-1]:
            pts.pop()
        print(i, tags.get('highway',tags.get('leisure','building')),tags.get('name',''),w.get('timestamp')[:10],
              ' '.join('%.3f %.3f'%pt for pt in pts),sep='\t',file=f)
