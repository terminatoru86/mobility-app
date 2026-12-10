"""Saint Paul MN public-records reply (10 Dec 2026): city ArcGIS services for bike racks (public right of way) and existing bikeways.
Downloaded to /home/claude/d10d/stp_*.json.  python3 -I tool/replies_dec10d.py
"""
import sys, json, math, hashlib, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/mob2/tool')
import add_pts
OUT = '/home/claude/mob2/data/trails_user/'
SRC = 'City of Saint Paul MN Public Works (public records reply, ArcGIS services), Dec 2026'
def km(ln): return sum(math.hypot((b[1] - a[1]) * 111.32, (b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1]))) for a, b in zip(ln, ln[1:]))
pts = []
for f in json.load(open('/home/claude/d10d/stp_racks.json')):
    p = f['properties']; g = f.get('geometry')
    if not g or (p.get('Status') or 'Active') != 'Active': continue
    lo, la = g['coordinates'][:2]
    t = {'amenity': 'bicycle_parking', 'source': SRC}
    if p.get('MaxSpaces'): t['capacity'] = str(p['MaxSpaces'])
    if p.get('ParkName'): t['name'] = p['ParkName'] + ' bike rack'
    pts.append([add_pts.hid('stp_rack', p['OBJECTID'], round(la, 5), round(lo, 5)), round(la, 6), round(lo, 6), t])
print('Saint Paul racks', len(pts), add_pts.add(pts, 8))
grp = collections.defaultdict(list)
for f in json.load(open('/home/claude/d10d/stp_bikeways.json')):
    p = f['properties']; g = f.get('geometry')
    if not g: continue
    if p.get('Notes') and 'Search Corridors' in p['Notes']: continue
    parts = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    nm = (p.get('NAME') or p.get('Label') or '').strip()
    grp[(nm, p['ExistingBikewayType'])] += [x for x in parts if len(x) > 1]
res = []
for (nm, lab), ls in sorted(grp.items()):
    res.append({'id': 'a/' + hashlib.sha1(f'saint_paul_mn|{nm}|{lab}'.encode()).hexdigest()[:12], 'name': f'{nm} ({lab.lower()})' if nm else f'Saint Paul {lab.lower()}',
                'ref': None, 'kind': 'bicycle', 'network': None, 'operator': 'City of Saint Paul MN', 'km': round(sum(km(x) for x in ls), 2),
                'tags': {'bike_facility': lab}, 'source': SRC, 'url': None, 'lines': [[v for c in x for v in (round(c[1], 5), round(c[0], 5))] for x in ls]})
json.dump(res, open(OUT + 'saint_paul_mn.json', 'w'), separators=(',', ':'))
print('Saint Paul lines', len(res), 'km', round(sum(r['km'] for r in res), 1))
