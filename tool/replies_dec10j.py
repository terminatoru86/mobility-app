"""City of Arcadia CA public records reply (10 Dec 2026): ArcGIS webmap 'Bike infrastructure as of 2021' (map-notes lines:
Existing Class 1/2/3 kept; county planned/proposed left out) and Bike_Racks feature layer (24 racks). Data in /home/claude/d10j.
    python3 -I tool/replies_dec10j.py
"""
import sys, json, math, hashlib, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
OUT = '/home/claude/mob2/data/trails_user/'; D = '/home/claude/d10j/'
SRC = 'City of Arcadia CA public records reply (city ArcGIS bike network 2021 + bike racks), Dec 2026'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
def ll(x, y): return [x / 6378137.0 * 180 / math.pi, (2 * math.atan(math.exp(y / 6378137.0)) - math.pi / 2) * 180 / math.pi]
LAB = {'Existing Class 1': 'Shared-use path (Class I)', 'Existing Class 2': 'Bike lane (Class II)', 'Existing Class 3': 'Bike route (Class III)'}
grp = collections.defaultdict(list)
for L in json.load(open(D + 'notes.json'))['layers']:
    for f in L.get('featureSet', {}).get('features', []):
        lab = LAB.get(f['attributes'].get('TITLE'))
        if lab and f['geometry'].get('paths'): grp[lab] += [[ll(*c[:2]) for c in p] for p in f['geometry']['paths']]
res = [{'id': 'a/' + hashlib.sha1(f'arcadia_ca|{lab}'.encode()).hexdigest()[:12], 'name': f'Arcadia {lab.lower()}', 'ref': None, 'kind': 'bicycle', 'network': None,
        'operator': 'City of Arcadia CA', 'km': round(sum(km(x) for x in ls), 2), 'tags': {'bike_facility': lab}, 'source': SRC, 'url': None,
        'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls if len(x) > 1]} for lab, ls in sorted(grp.items())]
json.dump(res, open(OUT + 'arcadia_ca.json', 'w'), separators=(',', ':')); print('Arcadia', [(r['name'], r['km']) for r in res])
pts = []
for f in json.load(open(D + 'arc_racks.json'))['features']:
    lo, la = f['geometry']['coordinates'][:2]; p = f['properties']
    t = {'amenity': 'bicycle_parking', 'source': SRC}
    if p.get('Location'): t['name'] = 'Bike rack - ' + p['Location']
    if p.get('AmenityCount'): t['capacity'] = str(p['AmenityCount'])
    pts.append([add_pts.hid('arcadia_rack', p['OBJECTID'], round(la, 5), round(lo, 5)), round(la, 6), round(lo, 6), t])
print('racks', len(pts), add_pts.add(pts, 8))
