"""Washoe County NV (Reno/Sparks): request #26-3732 was answered with 78 loose geodatabase pieces that cannot be downloaded/reassembled.
Interim source: Regional Transportation Commission of Washoe County public ArcGIS layer Multimodal_Data/PavedBikeFacilities
(downloaded 10 Dec 2026 to /home/claude/d10g/paved.json). Kept 'Existing Lane' and 'Existing Path' only (planned/proposed and
'Popular Ride' road suggestions left out). Data vintage ~2013-2020.   python3 -I tool/replies_dec10g.py
"""
import json, math, hashlib, collections
OUT = '/home/claude/mob2/data/trails_user/'
SRC = 'Regional Transportation Commission of Washoe County NV, public ArcGIS layer PavedBikeFacilities (Reno/Sparks), retrieved Dec 2026'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
LAB = {'Existing Lane': 'Bike lane', 'Existing Path': 'Shared-use path'}
grp = collections.defaultdict(list)
for f in json.load(open('/home/claude/d10g/paved.json'))['features']:
    p = f['properties']; g = f.get('geometry')
    if not g or p.get('Type') not in LAB: continue
    parts = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    grp[((p.get('FULLNAME') or '').strip(), LAB[p['Type']])] += [x for x in parts if len(x) > 1]
res = []
for (nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'washoe_nv|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'Reno/Sparks {lab.lower()}',
                'ref': None, 'kind': 'bicycle', 'network': None, 'operator': 'RTC Washoe', 'km': round(sum(km(x) for x in ls), 2),
                'tags': {'bike_facility': lab}, 'source': SRC, 'url': None, 'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]})
json.dump(res, open(OUT + 'washoe_nv.json', 'w'), separators=(',', ':'))
print('Washoe lines', len(res), 'km', round(sum(r['km'] for r in res), 1))
